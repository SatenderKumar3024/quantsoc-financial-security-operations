import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const dir=await mkdtemp(join(tmpdir(),'quantsoc-'));
const analyst='a'.repeat(32), approver='b'.repeat(32), url='http://127.0.0.1:18765';
const proc=spawn(process.env.PYTHON||'python',['-m','quantsoc.server'],{env:{...process.env,QUANTSOC_PORT:'18765',QUANTSOC_HOST:'127.0.0.1',QUANTSOC_DB:join(dir,'lab.db'),QUANTSOC_ANALYST_TOKEN:analyst,QUANTSOC_APPROVER_TOKEN:approver},stdio:'ignore'});
let browser;
try {
  for(let k=0;k<80;k++){try{if((await fetch(url)).ok)break}catch{}await new Promise(r=>setTimeout(r,125));}
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);await page.locator('#token').fill(analyst);await page.locator('#refresh').click();
  await page.getByText('Loaded authenticated database state.').waitFor();
  await page.locator('button[data-view="lab"]').click();
  await page.locator('#scenario').selectOption('mixed');
  await page.locator('#replay').click();
  await page.locator('#replayresult').getByText('incident_id',{exact:false}).waitFor();
  await page.locator('button[data-view="overview"]').click();
  assert.equal(await page.locator('#metrics .metric strong').allTextContents().then(a=>a.join(',')),'5,4,3,1');
  await mkdir('artifacts',{recursive:true});
  await page.screenshot({path:'artifacts/command-centre.png',fullPage:true});
  await page.locator('button[data-view="assets"]').click();
  assert.equal(await page.locator('#treemap svg').count(),1);
  await page.screenshot({path:'artifacts/asset-intelligence.png',fullPage:true});
  await page.locator('button[data-view="cases"]').click();
  await page.locator('#severityfilter').selectOption('critical');
  await page.locator('#caseview').getByRole('button',{name:'investigate',exact:true}).click();
  await page.locator('#caseview').getByRole('button',{name:'request',exact:true}).click();
  await page.locator('#caseview').getByRole('button',{name:'approve',exact:true}).click();
  await page.getByText('Forbidden',{exact:true}).waitFor();
  await page.locator('#token').fill(approver);await page.locator('#refresh').click();
  await page.getByText('Loaded authenticated database state.').waitFor();
  await page.locator('#caseview').getByRole('button',{name:'approve',exact:true}).click();
  await page.locator('#caseview').getByRole('button',{name:'recover',exact:true}).waitFor();
  await page.screenshot({path:'artifacts/incident-investigation.png',fullPage:true});
  await page.locator('#token').fill(analyst);await page.locator('#refresh').click();
  await page.getByText('Loaded authenticated database state.').waitFor();
  await page.locator('#caseview').getByRole('button',{name:'recover',exact:true}).click();
  await page.locator('#caseview').getByRole('button',{name:'resolve',exact:true}).click();
  await page.locator('#caseview').getByText('CRITICAL · resolved',{exact:true}).waitFor();
  await page.locator('button[data-view="evidence"]').click();
  await page.screenshot({path:'artifacts/evidence-audit.png',fullPage:true});
  assert.deepEqual(errors,[]);
  console.log('Browser smoke passed: charts, replay, authorization, recovery, audit; 4 screenshots captured.');
}finally{
  if(browser)await browser.close();
  if(proc.exitCode===null){const exited=new Promise(r=>proc.once('exit',r));proc.kill();await exited}
  await rm(dir,{recursive:true,force:true});
}
