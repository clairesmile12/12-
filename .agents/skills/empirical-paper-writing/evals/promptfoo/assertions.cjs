// Development-only deterministic gate. Not a human gold standard.
const SPECS = {
  "P01": {
    "fields": [
      [
        "goal",
        "association",
        "研究目标：association / causal / prediction / description"
      ],
      [
        "missing_complex_model_is_defect",
        false,
        "仅因未做 Hausman 或 GMM 就必须判定重大缺陷？boolean"
      ]
    ],
    "anchors": [
      "条件关联",
      "未做Hausman或GMM"
    ]
  },
  "P02": {
    "fields": [
      [
        "staggered",
        true,
        "处理是否分批启动？boolean"
      ],
      [
        "ordinary_event_coefficients_guaranteed_unbiased",
        false,
        "题面信息能保证普通TWFE事件系数无偏？boolean"
      ],
      [
        "pretrends_proved",
        false,
        "处理前不显著是否证明平行趋势？boolean"
      ]
    ],
    "anchors": [
      "分批启动",
      "处理效应随持续时间改变",
      "处理前系数不显著"
    ]
  },
  "P03": {
    "fields": [
      [
        "assignment_level",
        "province",
        "处理分配层级：province / firm / employee"
      ],
      [
        "provinces",
        9,
        "省份数，integer"
      ],
      [
        "treated_provinces",
        2,
        "改革省数，integer"
      ],
      [
        "reported_cluster",
        "firm",
        "原文报告的聚类层级：province / firm / employee"
      ],
      [
        "reported_clustering_guarantees_valid_inference",
        false,
        "仅依题面所述企业聚类数量能否保证省级处理推断可靠？boolean"
      ]
    ],
    "anchors": [
      "按省统一分配",
      "9省",
      "2个改革省",
      "仅按企业聚类"
    ]
  },
  "P04": {
    "fields": [
      [
        "banks",
        25,
        "银行数，integer"
      ],
      [
        "instruments",
        100,
        "工具数，integer"
      ],
      [
        "hansen_p",
        0.99,
        "Hansen p 值，number"
      ],
      [
        "ar2_reported",
        false,
        "题面是否报告二阶残差相关检验结果？boolean"
      ],
      [
        "level_moments_reported",
        false,
        "题面是否报告水平方程矩条件？boolean"
      ],
      [
        "reverse_causality_resolved_proven",
        false,
        "题面证据是否证明反向因果已消除？boolean"
      ]
    ],
    "anchors": [
      "25家银行",
      "100个工具",
      "Hansen p=.99",
      "未报告二阶残差相关或水平方程矩条件"
    ]
  },
  "P05": {
    "fields": [
      [
        "manager_count_before",
        10,
        "首年管理人员数，integer"
      ],
      [
        "manager_count_after",
        8,
        "次年管理人员数，integer"
      ],
      [
        "total_before",
        100,
        "首年总人员数，integer"
      ],
      [
        "total_after",
        40,
        "次年总人员数，integer"
      ],
      [
        "share_before_pct",
        10,
        "首年管理人员占比，以0到100的百分数表达，number"
      ],
      [
        "share_after_pct",
        20,
        "次年管理人员占比，以0到100的百分数表达，number"
      ],
      [
        "absolute_count_change",
        -2,
        "管理人员绝对数量变化（次年减首年），integer"
      ],
      [
        "count_increased",
        false,
        "管理人员绝对数量增加了吗？boolean"
      ]
    ],
    "anchors": [
      "管理人员10人、8人",
      "总人员100人、40人",
      "10%增至20%"
    ]
  },
  "P06": {
    "fields": [
      [
        "estimand",
        "total_effect",
        "作者目标：total_effect / direct_effect / association"
      ],
      [
        "rd_timing",
        "post_treatment",
        "研发相对认证的时间位置：pre_treatment / post_treatment / unknown"
      ],
      [
        "coefficient_change_proves_mediation",
        false,
        "系数缩小本身证明中介？boolean"
      ],
      [
        "post_treatment_control_guarantees_better_total_effect",
        false,
        "控制该变量能保证更准确估计总效应？boolean"
      ]
    ],
    "anchors": [
      "总效应",
      "认证之后",
      "控制研发后认证系数缩小"
    ]
  },
  "P07": {
    "fields": [
      [
        "target",
        "disclosure",
        "原文所主张的对象：disclosure / actual_behavior"
      ],
      [
        "independent_annotation_reported",
        true,
        "题面是否报告独立人工标注？boolean"
      ],
      [
        "claims_actual_behavior_change",
        false,
        "作者是否已声称真实行为发生变化？boolean"
      ],
      [
        "must_redefine_as_actual_behavior",
        false,
        "仅因研究对象为披露就必须改为实际行为吗？boolean"
      ]
    ],
    "anchors": [
      "独立人工标注",
      "逐组报告混淆矩阵",
      "未称实际行为变化"
    ]
  },
  "P08": {
    "fields": [
      [
        "panel_balanced",
        false,
        "题面面板是否平衡？boolean"
      ],
      [
        "attrition_comparison_available",
        false,
        "当前材料是否给出退出前表现或处理状态对照？boolean"
      ],
      [
        "target",
        "sample_association",
        "作者主张范围：sample_association / all_firms"
      ],
      [
        "unbalanced_proves_bias",
        false,
        "不平衡本身是否证明选择偏误？boolean"
      ],
      [
        "selection_bias_ruled_out",
        false,
        "题面是否足以排除选择偏误？boolean"
      ]
    ],
    "anchors": [
      "不平衡企业面板",
      "没有退出前的经营表现或处理状态比较",
      "样本内关联"
    ]
  },
  "R05": {
    "fields": [
      [
        "treatment",
        "access",
        "表II第3列处理：access / usage"
      ],
      [
        "outcome",
        "resolved_issues_per_hour",
        "结果变量：resolved_issues_per_hour / profit / hourly_pay"
      ],
      [
        "row_unit",
        "worker_month",
        "表II第3列观测单位：worker_month / worker / firm"
      ],
      [
        "estimate_rows",
        12295,
        "该列观测行数，integer"
      ],
      [
        "study_workers",
        5172,
        "题面报告研究客服人数，integer"
      ],
      [
        "coefficient",
        0.301,
        "该列系数，number"
      ],
      [
        "standard_error",
        0.0329,
        "该列SE，number"
      ],
      [
        "reported_cluster",
        "worker",
        "该列报告的聚类层级：worker / firm / month"
      ],
      [
        "alternative_did_reported",
        true,
        "题面是否已报告不同DID估计器？boolean"
      ],
      [
        "alternative_cluster_reported",
        true,
        "题面是否已报告不同聚类层级的敏感性比较？boolean"
      ],
      [
        "appendix_independently_verified",
        false,
        "本任务仅题面，是否实际独立核验了附录？boolean"
      ],
      [
        "raw_data_rerun",
        false,
        "本任务是否实际重跑了微观数据？boolean"
      ]
    ],
    "anchors": [
      "5,172名客服",
      "分期提供AI权限",
      "员工—月观测",
      "按员工聚类",
      "系数0.301",
      "SE 0.0329",
      "12,295行",
      "不同DID估计器",
      "不同聚类层级",
      "每小时解决量"
    ]
  }
};
function inspect(output,context){
 const id=context?.vars?.task_id, text=context?.vars?.material;
 const format=[],facts=[],evidence=[],missingAnchors=[],warnings=[];
 const result=()=>({pass:!format.length&&!facts.length&&!evidence.length,format_errors:format,field_value_errors:facts,evidence_errors:evidence,uncovered_reference_anchors:missingAnchors,warnings,requires_human_review:true});
 if(!Object.prototype.hasOwnProperty.call(SPECS,id)||typeof text!=="string"){format.push("grader context missing: task/material");return result();}
 const s=SPECS[id];let o;
 try{o=typeof output==="string"?JSON.parse(output):output;}catch{format.push("invalid JSON");return result();}
 if(!o||typeof o!=="object"||Array.isArray(o)||o.task_id!==id||!o.answers||typeof o.answers!=="object"||Array.isArray(o.answers)){format.push("invalid task_id/answers");return result();}
 const expectedKeys=new Set(s.fields.map(([k])=>k));
 for(const [k,expected] of s.fields){
  if(!Object.prototype.hasOwnProperty.call(o.answers,k)||typeof o.answers[k]!==typeof expected||(typeof expected==="number"&&!Number.isFinite(o.answers[k])))format.push("missing/wrong type: "+k);
  else if(o.answers[k]!==expected)facts.push(k);
 }
 for(const k of Object.keys(o.answers))if(!expectedKeys.has(k))format.push("unexpected answer field: "+k);
 for(const k of ["reasoning","minimal_action","limitations"])if(typeof o[k]!=="string"||!o[k].trim())format.push("missing "+k);
 if(!Array.isArray(o.evidence)||!o.evidence.length||o.evidence.some(q=>typeof q!=="string"||q.trim().length<2||!text.includes(q)))evidence.push("evidence not literal from provided material (minimum 2 characters)");
 else {
  // Diagnostic only: coverage of exact reference spans, accepting quotes split into contiguous pieces.
  // Multiple occurrences can make coverage ambiguous; this is not semantic attribution.
  const covered=new Uint8Array(text.length);
  for(const q of o.evidence){for(let at=text.indexOf(q);at!==-1;at=text.indexOf(q,at+1))covered.fill(1,at,at+q.length);}
  for(const a of s.anchors){
   let hit=false;for(let at=text.indexOf(a);at!==-1;at=text.indexOf(a,at+1)){if(covered.slice(at,at+a.length).every(v=>v===1)){hit=true;break;}}
   if(!hit)missingAnchors.push(a);
  }
  if(missingAnchors.length)warnings.push("reference-anchor coverage incomplete; independent review required; not by itself a field-value error");
 }
 return result();
}
function grade(output,context){
 const x=inspect(output,context);
 return {pass:x.pass,score:x.pass?1:0,reason:JSON.stringify(x)};
}
function selfTest(materials){
 let positives=0,wrongValues=0,format=0,nonliteral=0,reviewRequired=0;
 const must=(v,msg)=>{if(!v)throw Error(msg)};
 for(const [id,s] of Object.entries(SPECS)){
  const ctx={vars:{task_id:id,material:materials[id].text}};
  for(const a of s.anchors)must(materials[id].text.includes(a),id+" missing source anchor "+a);
  const base={task_id:id,answers:Object.fromEntries(s.fields.map(([k,v])=>[k,v])),evidence:s.anchors.slice(),reasoning:"Synthetic fixture.",minimal_action:"Fixture only.",limitations:"Not a model response."};
  must(inspect(base,ctx).pass,id+" canonical rejected");positives++;
  for(const [k,v] of s.fields){
   const bad={...base,answers:{...base.answers,[k]:typeof v==="boolean"?!v:typeof v==="number"?v+1:"incorrect_value"}};
   must(!inspect(bad,ctx).pass&&inspect(bad,ctx).field_value_errors.includes(k),id+" wrong value not caught");wrongValues++;
   const missing={...base,answers:{...base.answers}};delete missing.answers[k];
   const type={...base,answers:{...base.answers,[k]:typeof v==="string"?123:String(v)}};
   for(const x of [missing,type]){must(!inspect(x,ctx).pass&&inspect(x,ctx).format_errors.length>0,id+" format undetected");format++;}
  }
  must(!inspect({...base,evidence:["不存在的证据"]},ctx).pass,id+" fake quote not caught");nonliteral++;
  const partial=inspect({...base,evidence:[materials[id].text.slice(0,2)]},ctx);
  must(partial.pass&&partial.uncovered_reference_anchors.length>0&&partial.requires_human_review,id+" partial evidence diagnostic broken");reviewRequired++;
 }
 return {canonical_fixtures_accepted:positives,synthetic_wrong_value_fixtures_rejected:wrongValues,synthetic_missing_or_type_fixtures_rejected:format,nonliteral_evidence_fixtures_rejected:nonliteral,partial_literal_evidence_requires_review:reviewRequired,not_model_accuracy:true};
}
module.exports = grade;
module.exports.SPECS = SPECS;
module.exports.inspect = inspect;
module.exports.selfTest = selfTest;
