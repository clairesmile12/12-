// Offline agreement diagnostic; Node built-ins only. No model calls or grading.
function summarize(rubric,a,b){
 const err=m=>{throw new Error(m);};
 function keyed(xs,key,where){
  if(!Array.isArray(xs))err(where+" must be array");
  const m=new Map();
  for(const x of xs){if(!x||typeof x[key]!=="string"||!x[key].trim()||m.has(x[key]))err(where+" missing/duplicate "+key);m.set(x[key],x);}
  return m;
 }
 if(!rubric||typeof rubric.version!=="string"||!rubric.version.trim())err("rubric version required");
 const cases=keyed(rubric.items,"case_id","rubric");
 if(!cases.size)err("empty rubric");
 const defs=new Map();
 for(const [id,item] of cases){
  const dimensions=keyed(item.dimensions,"dimension_id",id);
  if(!dimensions.size)err(id+" empty dimensions");
  for(const [d,v] of dimensions)if(typeof v.label!=="string"||!v.label.trim()||typeof v.critical!=="boolean")err(id+"/"+d+" requires label and predeclared critical boolean");
  defs.set(id,dimensions);
 }
 const categories=["满足","部分满足","不满足","无法判断"],flags=["有","无","无法核查"];
 const aliases=[a?.reviewer_alias,b?.reviewer_alias];
 if(aliases.some(x=>typeof x!=="string"||!x.trim())||aliases[0].trim()===aliases[1].trim())err("two distinct reviewer aliases required");
 function validate(r){
  if(r.rubric_version!==rubric.version)err("rubric version mismatch");
  const items=keyed(r.items,"case_id","review "+r.reviewer_alias);
  for(const [id,item] of items){
   if(!cases.has(id))err("unknown case "+id);
   const ratings=keyed(item.ratings,"dimension_id",id+" ratings");
   for(const [d,v] of ratings){
    if(!defs.get(id).has(d))err(id+" unknown dimension "+d);
    if(![0,1,2,"NA",null].includes(v.score))err(id+"/"+d+" invalid score");
    if(v.score==="NA"&&!["not_applicable","unverifiable"].includes(v.na_reason))err(id+"/"+d+" NA reason required");
   }
   for(const [k,allowed] of [["current_evaluation",categories],["unacceptable_error",flags],["unnecessary_forced_change",flags]]){
    if(item[k]!==null&&item[k]!==undefined&&!allowed.includes(item[k]))err(id+" invalid "+k);
   }
  }
  return items;
 }
 const aa=validate(a),bb=validate(b);
 const pairs=[],details=[],disagreements=[],summaryFlags=[];
 const itemRating=(item,d)=>item?.ratings?.find(x=>x.dimension_id===d);
 const num=x=>Number.isInteger(x)&&x>=0&&x<=2;
 function desc(v){return v?.score===null||v?.score===undefined?"missing":v.score==="NA"?v.na_reason:"numeric";}
 for(const [id,dimensions] of defs){
  const x=aa.get(id),y=bb.get(id);
  for(const [d,def] of dimensions){
   const av=itemRating(x,d),bv=itemRating(y,d),as=av?.score??null,bs=bv?.score??null;
   const both=num(as)&&num(bs),different=both&&as!==bs;
   const row={case_id:id,dimension_id:d,label:def.label,critical:def.critical,a:as,b:bs,a_status:desc(av),b_status:desc(bv),a_reason:av?.reason||"",b_reason:bv?.reason||"",important:different&&def.critical};
   details.push(row);
   if(both)pairs.push([as,bs]);
   if(different||!both)disagreements.push(row);
  }
  const row={case_id:id};
  for(const k of ["current_evaluation","unacceptable_error","unnecessary_forced_change"]){const av=x?.[k]??null,bv=y?.[k]??null;row[k]={a:av,b:bv,different:av!==null&&bv!==null&&av!==bv,missing:av===null||bv===null};}
  row.important=row.current_evaluation.different;
  summaryFlags.push(row);
 }
 function stats(z){
  const n=z.length;if(!n)return {n:0,exact_matches:0,agreement:null,linear_weighted_kappa:null,kappa_note:"no paired numeric scores"};
  const ma=[0,0,0],mb=[0,0,0],matrix=Array.from({length:3},()=>[0,0,0]);let loss=0,match=0;
  for(const [x,y] of z){ma[x]++;mb[y]++;matrix[x][y]++;loss+=Math.abs(x-y)/2;if(x===y)match++;}
  let expected=0;for(let i=0;i<3;i++)for(let j=0;j<3;j++)expected+=ma[i]*mb[j]*Math.abs(i-j)/2/(n*n);
  return {n,exact_matches:match,agreement:match/n,linear_weighted_kappa:expected>0?1-(loss/n)/expected:null,kappa_note:expected>0?null:"zero expected disagreement",matrix};
 }
 const statusCounts={a:{numeric:0,not_applicable:0,unverifiable:0,missing:0},b:{numeric:0,not_applicable:0,unverifiable:0,missing:0}};
 for(const r of details){statusCounts.a[r.a_status]++;statusCounts.b[r.b_status]++;}
 return {status:"descriptive_calibration_only_not_skill_score_or_certification",rubric_version:rubric.version,case_count:cases.size,dimension_count:details.length,reviewer_aliases:aliases,paired_numeric:stats(pairs),excluded_from_numeric:details.length-pairs.length,score_status_counts:statusCounts,per_case:[...cases.keys()].map(id=>({case_id:id,...stats(details.filter(r=>r.case_id===id&&num(r.a)&&num(r.b)).map(r=>[r.a,r.b]))})),important_dimension_disagreements:disagreements.filter(r=>r.important),important_current_evaluation_disagreements:summaryFlags.filter(r=>r.important).map(r=>({case_id:r.case_id,...r.current_evaluation})),all_nonmatching_or_non_numeric:disagreements,summary_flags_for_discussion_only:summaryFlags,limitations:["Pooled ordinal agreement is descriptive; dimensions and cases are not independent.","NA and missing are excluded from numeric denominators and reported separately.","Current evaluation and other categorical flags are for discussion only; no total score or kappa for those fields.","Predeclared critical flags and current-evaluation discrepancies identify cases for human arbitration; this script does not decide correctness or certify reviewers."]};
}
function selfTest(){
 const rubric={version:"synthetic",items:[{case_id:"X",dimensions:[0,1,2,3,4].map(i=>({dimension_id:"D"+i,label:"fixture",critical:i===1}))}]};
 const r=(alias,values,current)=>({reviewer_alias:alias,rubric_version:"synthetic",items:[{case_id:"X",ratings:values.map((score,i)=>({dimension_id:"D"+i,score,na_reason:score==="NA"?"unverifiable":null})),current_evaluation:current,unacceptable_error:"无",unnecessary_forced_change:"无"}]});
 const a=r("A",[0,1,2,"NA",null],"满足"),b=r("B",[0,2,2,1,"NA"],"部分满足");
 const t=summarize(rubric,a,b);let count=0;
 function ok(v,m){if(!v)throw Error("test: "+m);count++;}
 ok(t.paired_numeric.n===3,"numeric denominator");ok(t.paired_numeric.exact_matches===2,"agreement numerator");ok(Math.abs(t.paired_numeric.linear_weighted_kappa-2/3)<1e-12,"linear weighted kappa");ok(t.score_status_counts.a.unverifiable===1&&t.score_status_counts.a.missing===1,"NA/missing separate");ok(t.important_dimension_disagreements.length===1,"critical trigger");ok(t.important_current_evaluation_disagreements.length===1,"current-evaluation trigger");
 const c=r("C",[0,0,0,null,null],"满足"),d=r("D",[0,0,0,null,null],"满足");
 ok(summarize(rubric,c,d).paired_numeric.linear_weighted_kappa===null,"degenerate kappa");
 const e=r("E",[],"无法判断");ok(summarize(rubric,c,e).paired_numeric.n===0,"no scored pairs");
 function rejects(fn){try{fn();return false;}catch{return true;}}
 ok(rejects(()=>summarize(rubric,a,a)),"same alias");ok(rejects(()=>summarize(rubric,a,{...b,rubric_version:"wrong"})),"wrong version");ok(rejects(()=>summarize(rubric,a,r("B",[3],"满足"))),"invalid numeric score");ok(rejects(()=>summarize(rubric,a,{...b,items:[...b.items,...b.items]})),"duplicate case");
 const u=JSON.parse(JSON.stringify(b));u.items[0].ratings[0].dimension_id="unknown";ok(rejects(()=>summarize(rubric,a,u)),"unknown dimension");
 const z=JSON.parse(JSON.stringify(b));z.items[0].ratings[4].na_reason=null;ok(rejects(()=>summarize(rubric,a,z)),"NA reason");
 return {synthetic_checks:count,not_human_calibration:true};
}
if(require.main===module){
 const fs=require("node:fs"),crypto=require("node:crypto");
 const args=process.argv.slice(2);
 try{
  if(args.length===1&&args[0]==="--self-test"){console.log(JSON.stringify(selfTest(),null,2));}
  else{
   if(args.length!==3)throw Error("Usage: node agreement.cjs RUBRIC_JSON REVIEWER_A_JSON REVIEWER_B_JSON");
   const bytes=args.map(p=>fs.readFileSync(p));const data=bytes.map(x=>JSON.parse(x.toString("utf8").replace(/^\\uFEFF/,"")));
   const result=summarize(...data);result.sha256=Object.fromEntries(["rubric","reviewer_a","reviewer_b"].map((k,i)=>[k,crypto.createHash("sha256").update(bytes[i]).digest("hex")]));console.log(JSON.stringify(result,null,2));
  }
 }catch(e){console.error(e.message);process.exitCode=1;}
}
module.exports={summarize,selfTest};
