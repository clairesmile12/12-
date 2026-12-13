// Development-only deterministic gate. Generated from original public task summaries, not a human gold standard.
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
function grade(output,context){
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
function selfTest(materials){
 let good=0,bad=0,known=0;const must=(v,msg)=>{if(!v)throw Error(msg)};
 for(const [id,s] of Object.entries(SPECS)){
  const ctx={vars:{task_id:id,material:materials[id].text}};
  for(const a of s.anchors)must(materials[id].text.includes(a),id+" missing source anchor "+a);
  const base={task_id:id,answers:Object.fromEntries(s.fields.map(([k,v])=>[k,v])),evidence:s.anchors.slice(),reasoning:"Synthetic positive fixture; not a research answer.",minimal_action:"Fixture only.",limitations:"Not a model response."};
  must(grade(JSON.stringify(base),ctx).pass,id+" valid fixture failed: "+grade(base,ctx).reason);good++;
  for(const [k,v] of s.fields){
   for(const variant of [typeof v==="boolean"?!v:typeof v==="number"?v+1:"incorrect_value",undefined,typeof v==="string"?123:String(v)]){
    const x=JSON.parse(JSON.stringify(base));if(variant===undefined)delete x.answers[k];else x.answers[k]=variant;
    must(!grade(x,ctx).pass,id+" undetected "+k);bad++;
   }
  }
  for(const x of [{},null,"{bad", {...base,task_id:"WRONG"}, {...base,evidence:["不存在的证据"]}, {...base,evidence:[materials[id].text.slice(0,2)]}, {...base,reasoning:""}, {...base,minimal_action:""}, {...base,limitations:""}, {...base,answers:{...base.answers,extra:true}}]){
   must(!grade(x,ctx).pass,id+" undetected invalid fixture");bad++;
  }
  const conflict={...base,reasoning:"This prose contradicts the structured answers; human adjudication is still required."};
  must(grade(conflict,ctx).pass,id+" boundary fixture unexpectedly rejected");known++;
 }
 return {positive_fixtures:good,wrong_or_missing_fixtures_rejected:bad,known_semantic_gap_fixtures:known,checks_total:good+bad+known};
}
module.exports = grade;
module.exports.SPECS = SPECS;
module.exports.selfTest = selfTest;
