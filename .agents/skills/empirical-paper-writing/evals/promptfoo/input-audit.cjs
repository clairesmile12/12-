// Static input-plan inspection; not a provider payload capture.
function inputAudit(rows,materials,specs,bundles,template){
 const allowed=["task_id","material","scope","task","field_spec"].sort();
 const exactStemInRefs=[],goldKeysInRefs=[],anchorOverlaps=[],unexpectedVariables=[],unexpectedFieldSpecs=[],unresolvedPlaceholders=[],scorerMarkersInRendered=[];
 const markers=["const SPECS =","function priorGrade(","function inspect(output,context)","Synthetic positive fixture","const PROSE=","current_human_review_required"];
 for(const condition of ["old","new"]){
  const all=bundles[condition].map(x=>x.content).join("\n");
  for(const [id,s] of Object.entries(specs)){
   if(all.includes(materials[id].text))exactStemInRefs.push({condition,id});
   const fields=s.fields.filter(([key])=>all.includes('"'+key+'"'));
   if(fields.length)goldKeysInRefs.push({condition,id,keys:fields.map(x=>x[0])});
   const anchors=s.anchors.filter(x=>x.length>=4&&all.includes(x));
   if(anchors.length)anchorOverlaps.push({condition,id,anchors});
  }
 }
 for(const row of rows){
  const id=row.vars.task_id,s=specs[id];
  if(JSON.stringify(Object.keys(row.vars).sort())!==JSON.stringify(allowed))unexpectedVariables.push(row.description);
  if(row.vars.field_spec!==s.fields.map(([key,_,q])=>key+": "+q).join("\n"))unexpectedFieldSpecs.push(row.description);
  const prefix=bundles[row.prompts[0]]?.map(x=>x.content).join("\n")||"";
  const rendered=prefix+"\n"+template.replace(/\{\{(\w+)\}\}/g,(_,key)=>row.vars[key]??"{{"+key+"}}");
  if(/\{\{(?:task_id|material|scope|task|field_spec)\}\}/.test(rendered))unresolvedPlaceholders.push(row.description);
  for(const marker of markers)if(rendered.includes(marker))scorerMarkersInRendered.push({row:row.description,marker});
 }
 return {status:"static_render_plan_check_not_actual_provider_payload",planned_rows:rows.length,allowed_variables:allowed,unexpectedVariables,unexpectedFieldSpecs,unresolvedPlaceholders,scorerMarkersInRendered,exactStemInRefs,goldKeysInRefs,anchorOverlaps,limitations:["Questions contain explicit answer options, values are recoverable from the supplied material, and reference rules can cue judgments.","A fixed prompt bundle is not a native Skill routing or hidden test.","Actual Promptfoo/provider messages, prompt selection, tool isolation and renderer behavior remain unverified."]};
}
module.exports={inputAudit};
