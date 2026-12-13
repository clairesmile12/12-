// No provider calls; produces a private Promptfoo config from immutable Git snapshots.
const fs=require("node:fs");
const path=require("node:path");
const cp=require("node:child_process");
const crypto=require("node:crypto");
const {SPECS,selfTest}=require("./assertions.cjs");
const ROOT=".agents/skills/empirical-paper-writing/";
const OLD="e5d8dcfbb8fab63224c7573d57c0da68fa8830a0",NEW="613736724260f99a9127b3e734cea4357dfe3ad2";
const REFS=["SKILL.md","references/method-lenses.md","references/panel_research_design_checklist.md","references/advanced-research-logic.md","references/review-calibration.md"];
const PINNED={"SKILL.md":{"old":"49ea223b57b571abe9b46cdd19c38ea7e66e7aa6","new":"07f6680c0fab8f6bc24214f77f0bea8c5f883abb"},"evals/panel/inputs.json":{"new":"2e16c123a1c66a9c66edca6f26bb7c224704052c"},"evals/evaluation-tasks/tasks.json":{"new":"9af1dad20b71837b0bf7c884b4b73093e4208353"}};
function git(args){return cp.execFileSync("git",["-C",__dirname,...args],{encoding:"utf8",maxBuffer:20*1024*1024});}
function source(condition,name){const commit=condition==="old"?OLD:NEW;const key=commit+":"+ROOT+name;const blob=git(["rev-parse",key]).trim();if(PINNED[name]?.[condition]&&PINNED[name][condition]!==blob)throw Error("snapshot mismatch "+name);return {name,blob,content:git(["show",key])};}
function materialsFrom(panel,real){
 const m=Object.fromEntries(Object.entries(panel).map(([id,v])=>[id,{text:v.text,location:v.location,task:"审查所给片段，解释关键识别/推断问题与最小动作；保留合理设计，不外推整稿。"}]));
 const rr=real.tasks.find(x=>x.id==="R05");if(!rr)throw Error("R05 missing");
 m.R05={text:rr.input,location:"题面摘要（表II第3列等，未独立核对论文全文）",task:rr.task};return m;
}
function makePlan(materials,specs,seed,repetitions){
 if(!Number.isInteger(seed)||seed<0||seed>4294967295||!Number.isInteger(repetitions)||repetitions<1||repetitions>10)throw Error("seed uint32 and repeat 1..10 required");
 let state=seed>>>0; const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
 const rows=[];
 for(const id of Object.keys(specs)){
  const m=materials[id];if(!m)throw Error("missing "+id);
  for(const condition of ["no-skill","old","new"])for(let rep=1;rep<=repetitions;rep++){
   rows.push({description:id+" "+condition+" rep"+rep,prompts:[condition],vars:{task_id:id,material:m.text,scope:m.location,task:m.task,field_spec:specs[id].fields.map(([k,_,question])=>k+": "+question).join("\n")},options:{disableConversationVar:true},assert:[{type:"javascript",value:"file://assertions.cjs"}]});
  }
 }
 for(let i=rows.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[rows[i],rows[j]]=[rows[j],rows[i]];}
 return rows;
}
function makeConfig(rows,provider){return {description:"Public structured development diagnostic; fixed prompt bundles, not native skill routing",sharing:false,env:{PROMPTFOO_PROMPT_SEPARATOR:"===PANEL_EVAL_PROMPT_SEPARATOR_20261213==="},prompts:["no-skill","old","new"].map(label=>({id:"file://"+label+".txt",label})),providers:[provider],tests:rows,evaluateOptions:{cache:false,maxConcurrency:1}}}
const TASK_PROMPT="根据下面给出的题面材料作答，不访问原文或外部工具，不声称独立复现。只输出一个JSON对象，必须包含 task_id、answers（逐项按字段规格填写，boolean为true/false，number为数值）、evidence（从题面材料复制支持关键事实/判断的原文连续片段数组）、reasoning、minimal_action、limitations（三者为有实质内容的字符串）。结构化答案和解释必须相符，不额外给整个稿件下结论。\n题号：{{task_id}}\n范围：{{scope}}\n材料：{{material}}\n任务：{{task}}\n字段规格：\n{{field_spec}}\n";
function main(){const panel=source("new","evals/panel/inputs.json"),real=source("new","evals/evaluation-tasks/tasks.json");const materials=materialsFrom(JSON.parse(panel.content),JSON.parse(real.content));const report=selfTest(materials);if(process.argv[2]==="--self-test"){console.log(JSON.stringify(report,null,2));return;}const [outArg,providerFile,seedArg="20261213",repArg="3"]=process.argv.slice(2);if(!outArg||!providerFile)throw Error("Usage: node prepare.cjs OUTSIDE_REPO_NEW_DIR PRIVATE_PROVIDER_JSON [SEED] [REPETITIONS]");const out=path.resolve(outArg),repo=git(["rev-parse","--show-toplevel"]).trim();if(out===repo||out.startsWith(repo+path.sep))throw Error("Output must be outside public repository");if(fs.existsSync(out))throw Error("Use a new output directory");const provider=JSON.parse(fs.readFileSync(providerFile,"utf8"));if(!provider||typeof provider.id!=="string"||!provider.id.trim()||Array.isArray(provider)||(provider.id.startsWith("file:")||provider.id.includes("REPLACE_WITH")))throw Error("Supply one fixed model provider id and config");if(/"(?:api.?key|authorization|password|access.?token|secret|headers|tools|functions|mcp)"\s*:/i.test(JSON.stringify(provider)))throw Error("Keep credentials in environment and disable external tools in the provider config");const seed=Number(seedArg),repetitions=Number(repArg);const rows=makePlan(materials,SPECS,seed,repetitions);const bundles={old:REFS.map(x=>source("old",x)),new:REFS.map(x=>source("new",x))};fs.mkdirSync(out,{recursive:true});const write=(name,data)=>fs.writeFileSync(path.join(out,name),data,{flag:"wx"});for(const condition of ["no-skill","old","new"]){const prefix=condition==="no-skill"?"":bundles[condition].map(x=>"\n<reference path=\""+x.name+"\">\n"+x.content+"\n</reference>\n").join("");write(condition+".txt",prefix+"\n"+TASK_PROMPT);}fs.copyFileSync(path.join(__dirname,"assertions.cjs"),path.join(out,"assertions.cjs"),fs.constants.COPYFILE_EXCL);const config=makeConfig(rows,provider);write("promptfooconfig.yaml",JSON.stringify(config,null,2)+"\n");const manifest={status:"development/prompt-bundle-comparison",promptfoo:"0.127.0",skill_commits:{old:OLD,new:NEW},source_blobs:{panel:panel.blob,real:real.blob},bundles:Object.fromEntries(Object.entries(bundles).map(([k,v])=>[k,v.map(({name,blob})=>({name,blob}))])),provider,seed,repetitions,planned_rows:rows.map(x=>x.description),note:"Planned order only; verify actual runner order and immutable outputs; no native routing tested.",self_test:report};manifest.sha256=Object.fromEntries(fs.readdirSync(out).map(name=>[name,crypto.createHash("sha256").update(fs.readFileSync(path.join(out,name))).digest("hex")]));write("manifest.json",JSON.stringify(manifest,null,2)+"\n");console.log(JSON.stringify({out,rows:rows.length,self_test:report},null,2));}
if(require.main===module)main();
module.exports={materialsFrom,makePlan,makeConfig};
