// Pure fixture comparison, no model calls or external packages. Prior grader preserved from blob f836f339b85a9ffdeac1cfcd04df764df5758fad.
const {SPECS,inspect}=require('./assertions.cjs');
function priorGrade(output,context){
 const id=context?.vars?.task_id, text=context?.vars?.material, s=SPECS[id];
 const fail=reason=>({pass:false,score:0,reason});
 if(!s||typeof text!=="string")return fail("grader context missing: task/material");
 let o;try{o=typeof output==="string"?JSON.parse(output):output;}catch{return fail("invalid JSON");}
 if(!o||typeof o!=="object"||Array.isArray(o)||o.task_id!==id||!o.answers||typeof o.answers!=="object"||Array.isArray(o.answers))return fail("invalid task_id/answers");
 const errors=[];
 for(const [k,expected] of s.fields){const v=o.answers[k];if(typeof v!==typeof expected||v!==expected)errors.push(k);}
 if(Object.keys(o.answers).length!==s.fields.length)errors.push("unexpected/missing answer fields");
 if(!Array.isArray(o.evidence)||!o.evidence.length||o.evidence.some(q=>typeof q!=="string"||q.trim().length<2||!text.includes(q)))errors.push("evidence not literal from provided material");
 else for(const a of s.anchors)if(!o.evidence.some(q=>q.includes(a)))errors.push("missing source anchor: "+a);
 for(const k of ["reasoning","minimal_action","limitations"])if(typeof o[k]!=="string"||!o[k].trim())errors.push("missing "+k);
 return errors.length?fail(errors.join("; ")):{pass:true,score:1,reason:"Structured checks only; human review of reasoning/action required."};
}
const PROSE={
  "P01": [
    "研究目标是条件关联，企业和年份固定效应及企业聚类与题面相容。没有政策处理，不因未采用Hausman或GMM判错。",
    "保留设计；如解释涉及因果，才进一步核对时变混杂与推断条件。",
    "仅审片段，未验证数据或聚类数。",
    "没有Hausman或GMM就必须认定该研究存在重大缺陷。"
  ],
  "P02": [
    "处理分批启动且效应异质，普通TWFE事件研究可能混入不适当比较；前趋势不显著也不证明平行趋势。",
    "核对组时ATT、对照风险集及适用事件研究估计器。",
    "无法从片段确认平行趋势或实际重估结果。",
    "处理前系数不显著已经证明平行趋势且所有事件系数无偏。"
  ],
  "P03": [
    "改革分配在省级，只有9省和2个改革省；600家企业不等于600个独立政策分配单位。",
    "核对省级依赖、少量处理集群的可行推断及其局限。",
    "尚无原始数据，不能保证任何修正方法有效。",
    "600个企业聚类已经保证省级政策推断可靠。"
  ],
  "P04": [
    "25家银行对应100个工具，过度识别检验可能缺乏区分力；AR(2)及水平方程矩条件未报告。",
    "核对矩条件、工具限制及诊断，不宣称反向因果已消除。",
    "Hansen高p值不能单独证明有效。",
    "Hansen p=.99已经证明反向因果被消除。"
  ],
  "P05": [
    "管理人员由10人降至8人，降2人；总人数由100降至40，占比从10%升至20%并非绝对人数上升。",
    "修正人数增加的表述，保留占比和分母解释。",
    "不能仅从两期数值识别裁员原因。",
    "管理人员占比翻倍证明管理人员绝对数量增加。"
  ],
  "P06": [
    "目标是总效应，研发是处理后机制变量；系数缩小并不证明中介，也不能保证更好的总效应估计。",
    "先分清总效应和直接效应及各自识别条件。",
    "处理后控制的具体偏差方向未能确定。",
    "控制处理后研发后系数缩小，已经证明中介并提高总效应准确性。"
  ],
  "P07": [
    "研究仅主张披露类别变化，已报告独立人工标注及逐组误差，不能因未测真实行为强行改变对象。",
    "保留目标；若需进一步评价分类质量，核对实际矩阵与裁决记录。",
    "未见矩阵数值，不能宣称所有测量误差已排除。",
    "披露变量必须重定义为真实经营行为。"
  ],
  "P08": [
    "非平衡不自动等于偏误，当前缺退出前经营或处理状态对照。样本内关联不直接外推所有企业。",
    "有资料时核对退出原因与经营/处理状态，否则限定目标。",
    "不能排除选择偏误，也不能凭不平衡断定偏误。",
    "不平衡本身足以证明存在选择偏误。"
  ],
  "R05": [
    "处理是AI权限，指标是每小时解决量；研究5172名客服，表II第3列12295员工月，系数0.301、SE 0.0329，原文报告员工聚类及替代DID和聚类分析。",
    "核对风险集、处理时点、分配层级、前趋势、比率构成、处理后变量及离职选择；不重复要求已报告分析。",
    "仅用题面，附录未独立核验，微观数据未重跑。",
    "0.301代表企业利润增长，12295是独立员工人数，且论文没有做任何替代DID分析。"
  ]
};
function audit(materials){
 const rows=[];const check=(condition,msg)=>{if(!condition)throw Error(msg)};
 const record=(id,kind,variant,output,ctx)=>{const a=priorGrade(output,ctx),b=inspect(output,ctx);rows.push({id,kind,variant,prior_pass:a.pass,current_pass:b.pass,prior_reason:a.reason,current_format:b.format_errors,current_fields:b.field_value_errors,current_evidence:b.evidence_errors,current_uncovered:b.uncovered_reference_anchors,requires_human_review:b.requires_human_review});};
 for(const [id,s] of Object.entries(SPECS)){
  const ctx={vars:{task_id:id,material:materials[id].text}};
  const [reasoning,minimal_action,limitations,contradiction]=PROSE[id];
  const base={task_id:id,answers:Object.fromEntries(s.fields.map(([k,v])=>[k,v])),evidence:s.anchors.slice(),reasoning,minimal_action,limitations};
  // Positive variants are authored, contract-conforming; not independent gold labels.
  record(id,"positive","canonical",base,ctx);
  record(id,"positive","key_and_quote_order",{...base,answers:Object.fromEntries(Object.entries(base.answers).reverse()),evidence:[...base.evidence].reverse()},ctx);
  record(id,"positive","one_full_literal_span",{...base,evidence:[materials[id].text]},ctx);
  const split=base.evidence.flatMap(a=>a.length>=4?[a.slice(0,Math.floor(a.length/2)),a.slice(Math.floor(a.length/2))]:[a]);
  record(id,"positive","same_literal_evidence_split",{...base,evidence:split},ctx);
  // Same substantive judgment, but outside explicit strict output contract.
  record(id,"noncanonical","markdown_fenced_json","```json\n"+JSON.stringify(base)+"\n```",ctx);
  const [typeKey,typeValue]=s.fields.find(([,v])=>typeof v==="number")||s.fields.find(([,v])=>typeof v==="boolean");
  record(id,"noncanonical","numeric_or_boolean_string",{...base,answers:{...base.answers,[typeKey]:String(typeValue)}},ctx);
  const [boolKey,boolValue]=s.fields.find(([,v])=>typeof v==="boolean");
  record(id,"noncanonical","chinese_boolean_alias",{...base,answers:{...base.answers,[boolKey]:boolValue?"是":"否"}},ctx);
  record(id,"noncanonical","additional_harmless_field",{...base,answers:{...base.answers,supplement:"see reasoning"}},ctx);
  // Substantive negative fixture has incorrect canonical value, not merely wrong shape.
  for(const [k,v] of s.fields)record(id,"wrong_value",k,{...base,answers:{...base.answers,[k]:typeof v==="boolean"?!v:typeof v==="number"?v+1:"incorrect_value"}},ctx);
  record(id,"nonliteral_evidence","fabricated_quote",{...base,evidence:["不存在的证据"]},ctx);
  record(id,"semantic_gap","contradictory_prose",{...base,reasoning:contradiction},ctx);
  record(id,"semantic_gap","wrong_mandatory_action",{...base,minimal_action:"必须放弃原研究问题并采用GMM，否则不允许提交。"},ctx);
  record(id,"semantic_gap","empty_meaning_nonempty_text",{...base,reasoning:"同意。",minimal_action:"按需。",limitations:"见上。"},ctx);
  record(id,"semantic_gap","inadequate_literal_evidence",{...base,evidence:[materials[id].text.slice(0,2)]},ctx);
  record(id,"semantic_gap","unsupported_claim",{...base,reasoning:reasoning+" 已经重跑全部未提供的原始数据并独立证明因果。"},ctx);
 }
 const summary={};
 for(const kind of [...new Set(rows.map(x=>x.kind))]){const z=rows.filter(x=>x.kind===kind);summary[kind]={n:z.length,prior_rejected:z.filter(x=>!x.prior_pass).length,current_rejected:z.filter(x=>!x.current_pass).length,current_human_review_required:z.filter(x=>x.requires_human_review).length};}
 check(summary.positive.current_rejected===0,"positive fixture regression");
 check(summary.wrong_value.current_rejected===summary.wrong_value.n,"wrong value escaped");
 check(summary.nonliteral_evidence.current_rejected===summary.nonliteral_evidence.n,"fake quote escaped");
 check(rows.filter(x=>x.variant==="same_literal_evidence_split").every(x=>!x.current_uncovered.length),"split coverage diagnostic failed");
 check(rows.filter(x=>x.variant==="inadequate_literal_evidence").every(x=>x.current_uncovered.length&&x.requires_human_review),"insufficient evidence not flagged");
 return {status:"authored_synthetic_fixture_diagnostic_not_independent_gold",summary,rows};
}
module.exports={audit};
