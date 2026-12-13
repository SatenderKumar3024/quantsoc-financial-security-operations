// Run the pinned TradeShield Lab; no credentials or real broker activity.
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { writeFile } from "node:fs/promises";
const {Lab}=await import(pathToFileURL(resolve(process.argv[2],"docs/engine.mjs")));
const lab=new Lab(),events=[],reviews=[];
for(const n of [0,2,4,7,9,10,11,12,13,14]){
  events.push(lab.handle(lab.request(n)));
  const r=lab.analyzeNext();
  if(r)reviews.push(r);
}
await writeFile(process.argv[3],JSON.stringify({synthetic:true,source_revision:"82166b1087b938fec7b0490926999d21639df7bb",run_id:"tradeshield-defensive-fixture",events,reviews},null,2)+"\n");
