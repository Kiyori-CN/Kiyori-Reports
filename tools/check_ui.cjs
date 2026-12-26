/* Isolated tests for generated local pages. No user profile, extension, service or network dependency. */
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const { pathToFileURL } = require("node:url");
const {chromium} = require("playwright-core");
const root=path.resolve(__dirname,"..");
const folder=path.join(root,"work");
const home=pathToFileURL(path.join(root,"index.html")).href;
const url=p=>pathToFileURL(path.join(root,p)).href;
const catalog=JSON.parse(fs.readFileSync(path.join(root,"catalog.json"),"utf8"));
const issues=JSON.parse(fs.readFileSync(path.join(root,"_tracking/issues.json"),"utf8")).items;
const shots=process.argv.includes("--shots");
const chrome=process.env.REPORTS_CHROME||"C:/Program Files/Google/Chrome/Application/chrome.exe";
const problems=[];
const viewportErrors=[];
const reportById=id=>catalog.batches.find(b=>b.id===id);
const issueById=uid=>issues.find(b=>b.uid===uid);
async function screenshot(page,name){
 if(shots)await page.screenshot({path:path.join(folder,name+".png"),animations:"disabled"});
}
async function fits(page,label){
 const test=await page.evaluate(()=>({width:document.documentElement.clientWidth,
  total:document.documentElement.scrollWidth,
  overflow:[...document.querySelectorAll('main,header,.layout')].filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>e.tagName)}));
 if(test.width+1<test.total||test.overflow.length)viewportErrors.push({label,...test});
}
async function landed(page,line){
 await page.waitForFunction(n=>location.hash==="#L"+n&&document.getElementById("L"+n)!==null,line);
 const box=await page.evaluate(n=>{
  const row=document.getElementById("L"+n);
  const rect=row.getBoundingClientRect();
  return {top:rect.top, bottom:rect.bottom, header:document.querySelector("header").getBoundingClientRect().bottom,
     viewport:window.innerHeight, label:row.textContent.trim().slice(0,32)}
 },line);
 assert(box.top>=box.header-1&&box.top<box.viewport,JSON.stringify(box));
}
(async()=>{
 const browser=await chromium.launch({headless:true,chromiumSandbox:true,executablePath:chrome,
    args:["--disable-background-networking","--no-first-run","--no-default-browser-check"]});
 try{
  const ctx=await browser.newContext({locale:"zh-CN",offline:true,acceptDownloads:false});
  ctx.on("request",q=>{if(!q.url().startsWith("file://")&&!q.url().startsWith("data:"))problems.push(q.url())});
  const p=await ctx.newPage();
  p.on("console",m=>{if(m.type()==="error")problems.push(m.text().slice(0,190))});
  p.on("pageerror",e=>problems.push(e.message));
  p.on("requestfailed",r=>{if(!r.failure()?.errorText.includes("ABORTED"))problems.push(r.url())});
  p.setDefaultTimeout(5000);
  await p.goto(home);
  assert.equal(await p.locator("details.batch").count(),catalog.stats.batches);
  assert.equal(await p.locator("#shelves a").nth(1).locator("span").textContent(),catalog.categories["01"]);
  assert.equal(catalog.stats.files,catalog.stats.originals+catalog.stats.excerpts+catalog.stats.restored+catalog.stats.generated);
  const widths=[1440,1024,768,390,320];
  for(const width of widths){
    await p.setViewportSize({width,height:width===1440?980:845});
    await fits(p,"home-"+width);
    await screenshot(p,"home-"+width);
  }
  // Exercise the three entry points without the network or an installed MCP client.
  await p.locator("#desk-tab").click();
  await p.waitForSelector("#desk-title");
  assert.equal(await p.locator(".template-grid>a").count(),10);
  for(const href of await p.locator(".template-grid>a").evaluateAll(a=>a.map(x=>x.getAttribute("href")))){
   assert(JSON.parse(fs.readFileSync(path.join(root,href),"utf8")).example);
  }
  for(const width of [1440,1024,830,768,732,620,390,360,320]){
   await p.setViewportSize({width,height:width===1440?970:840});
   await fits(p,"desk-"+width);
   if([1440,390].includes(width))await screenshot(p,"desk-"+width);
  }
  await p.locator('[data-prompt="implement"]').click();
  assert((await p.locator('#copy-value').inputValue()).includes('issues.get'));
  await p.keyboard.press('Escape');
  assert.equal(await p.locator('#copy-box').isVisible(),false);
  await p.goto(home+"#issues");
  await p.waitForSelector("#place:visible");
  await p.locator("#place").selectOption("relocated");
  assert.equal(await p.locator("#count").innerText(),issues.filter(r=>r.flags.includes("relocated")).length+" 项");
  await p.locator("#advanced").click();
  await p.locator("#agent").selectOption("Codex");
  assert.equal(await p.locator("#count").innerText(),issues.filter(r=>r.flags.includes("relocated")&&r.agent==="Codex").length+" 项");
  await fits(p,"advanced-320");
  await p.goto(home+"#issues?open=20261218-full%2FGROUP-07");
  await p.waitForSelector('.issue[open] .loc-box');
  const row=p.locator('.issue[open]');
  await row.locator('[data-action="brief"]').click();
  assert((await p.locator('#copy-value').inputValue()).includes("FunctionalPrompts.kt"));
  await p.locator('#copy-box form button').click();
  await p.waitForSelector("#copy-box",{state:"hidden"});
  await row.locator('[data-action="locate"]').click();
  assert((await p.locator('#copy-value').inputValue()).includes('20261218-full/GROUP-07 --live'));
  await p.keyboard.press("Escape");
  const [download]=await Promise.all([p.waitForEvent("download"),row.locator('[data-action="download"]').click()]);
  assert.equal(download.suggestedFilename(),"20261218-full_GROUP-07.json");
  assert.equal(await row.locator(".places li").count(),issueById("20261218-full/GROUP-07").code.length);
  await row.locator('.more-locations summary').click();
  for(const width of [1320,835,730,390,320]){
   await p.setViewportSize({width,height:900});
   await row.locator(".loc-box").evaluate(el=>el.scrollIntoView());
   await fits(p,"locate-"+width);
   if(width===390||width===1320)await screenshot(p,"locate-"+width);
  }
  await row.locator('.places a').first().click();
  await p.waitForFunction(()=>document.querySelector("#search").value.endsWith(".kt"));
  assert((await p.locator(".issue").count())>=1);
  await p.goto(home);
  await p.waitForSelector(".hero:visible");
  await p.setViewportSize({width:1320,height:880});
  await p.locator("#shelves a").filter({hasText:"技术调研与竞品分析"}).click();
  await p.waitForFunction(()=>document.querySelector("#heading").textContent==="技术调研与竞品分析");
  assert.equal(await p.locator(".batch").count(),catalog.batches.filter(b=>b.category==="09").length);
  await p.locator("#clear").click();
  await p.waitForSelector(".hero:visible");
  await p.locator("#sort").click();
  assert.equal(await p.locator(".batch").first().getAttribute("data-key"),catalog.batches.at(-1).id);
  await p.locator("#sort").click();
  await p.keyboard.press("/");
  assert(await p.locator("#search").evaluate(el=>el===document.activeElement));
  await p.locator("#search").fill("20261218-full/FILE-01");
  await p.waitForSelector(".batch[open]");
  assert.equal(await p.locator(".batch").count(),1);
  const direct=p.locator(".batch[open] .row-actions a").first();
  assert.equal(await direct.getAttribute("href"),issueById("20261218-full/FILE-01").url);
  await direct.click();
  await landed(p,issueById("20261218-full/FILE-01").line);
  await p.goBack();
  await p.waitForSelector(".batch[open]");
  await p.locator("#search").focus();
  await p.keyboard.press('Escape');
  assert.equal(await p.locator("#search").inputValue(),"");
  await p.locator("#search").fill("旧笔记");
  await p.waitForSelector(".batch[open]");
  assert((await p.locator(".docs a.has-hit").count())>0);
  await p.locator("#search").fill("ZZZ___未找到_测试");
  await p.waitForSelector(".empty");
  await p.locator("[data-reset]").click();
  await p.waitForSelector(".hero:visible");
  await p.locator("#kind").selectOption("交接材料");
  assert.equal(await p.locator(".batch").count(),catalog.batches.filter(b=>b.kind==="交接材料").length);
  await p.locator("#kind").selectOption("");
  await p.locator("#issues-tab").click();
  await p.waitForSelector(".issue");
  assert.equal(await p.locator("#count").innerText(),issues.length+" 项");
  await screenshot(p,"issues");
  await p.locator(".pages a").nth(1).click();
  await p.waitForFunction(()=>location.hash.includes("page=2")&&document.querySelector(".pages a[aria-current]").textContent==="2");
  assert.equal(await p.locator(".issue").first().getAttribute("data-key"),issues[30].uid);
  await p.locator("#shelves a").filter({hasText:"批量移动与文件恢复"}).click();
  await p.waitForFunction(()=>document.querySelector("#heading").textContent==="批量移动与文件恢复");
  assert.equal(await p.locator(".issue").count(),issues.filter(v=>v.topic==="批量移动与文件恢复").length);
  await p.locator("#evidence").selectOption("静态确认");
  assert.equal(await p.locator(".issue").count(),issues.filter(v=>v.topic==="批量移动与文件恢复"&&v.evidence==="静态确认").length);
  await p.locator("#clear").click();
  await p.waitForFunction(()=>location.hash==="#issues");
  const current="20261218-full/FILE-01", target=issueById(current);
  await p.locator("#batch").selectOption("20261218-full");
  assert.equal(await p.locator("#count").innerText(),reportById("20261218-full").expected+" 项");
  await p.locator("#search").fill("FILE-01");
  const found=p.locator('.issue[data-key="'+current+'"]');
  await found.locator("summary").click();
  const href=await found.getByText("此条链接").getAttribute("href");
  await p.goto(home+href);
  await p.waitForSelector('.issue[open]');
  await found.locator(".row-actions a").first().click();
  await landed(p,target.line);
  await fits(p,"reader");
  await screenshot(p,"reader");
  await p.goBack();
  await p.waitForSelector('.issue[open]');
  assert.equal(await p.locator("#search").inputValue(),"FILE-01");
  await p.locator("#clear").click();
  await p.waitForFunction(()=>location.hash==="#issues");
  await p.locator("#follow").selectOption("yes");
  assert.equal(await p.locator("#count").innerText(),issues.filter(v=>v.historical).length+" 项");
  const old=issueById("20261211-enterprise/F01");
  const historical=p.locator('[data-key="'+old.uid+'"]');
  await historical.locator("summary").click();
  await historical.getByText("后续复核原文").click();
  await landed(p,old.historical.line);
  await p.setViewportSize({width:390,height:844});
  await p.emulateMedia({colorScheme:"dark"});
  await p.goto(home+"#issues?batch=20261218-full");
  await p.locator("#topic").selectOption("题库与学习记录");
  assert.equal(await p.locator(".issue").count(),issues.filter(i=>i.topic==="题库与学习记录"&&i.batch==="20261218-full").length);
  await p.locator(".issue summary").first().click();
  await fits(p,"dark-mobile-issues");
  await screenshot(p,"dark-mobile-issues");
  await p.locator(".issue[open] .row-actions a").first().click();
  const first=issues.find(i=>i.topic==="题库与学习记录"&&i.batch==="20261218-full");
  await landed(p,first.line);
  await fits(p,"dark-mobile-reader");
  await screenshot(p,"dark-mobile-reader");
  await p.goto(home);
  await screenshot(p,"dark-mobile-home");
  await p.emulateMedia({colorScheme:"light"});
  await p.setViewportSize({width:320,height:785});
  await p.goto(home+"#library?open=20261218-full");
  await p.waitForSelector(".batch[open]");
  await fits(p,"open-batch-320");
  await p.locator("#category").selectOption("08");
  assert.equal(await p.locator(".batch").count(),catalog.batches.filter(i=>i.category==="08").length);
  const audit=issueById("20261226-full-audit/F44-01");
  for(const [id,href] of Object.entries(audit.auditLinks)){
    await p.goto(home+"#issues?batch="+audit.batch+"&q=G345%20W001&open="+encodeURIComponent(audit.uid));
    const open=p.locator('.issue[open][data-key="'+audit.uid+'"]');
    await open.waitFor();
    await fits(p,"audit-"+id);
    await open.locator('a[href="'+href+'"]').click();
    await landed(p,Number(href.split("#L")[1]));
    assert((await p.locator("tr:target").textContent()).includes(id));
  }
  await p.goto(home+"#issues");
  await p.waitForSelector(".issue");
  await fits(p,"all-issues-320");
  await p.locator("#search").fill("RoomDatabaseFileSwapTransaction");
  assert((await p.locator(".issue").count())>0);
  let guideCount=0;
  for(const title of ["guide","sources","maintenance","terms","architecture","agent-guide","start","analysis","submission","implementation","verification","mcp","reports","findings","evidence","locations","reviews","status"]){
    guideCount++;
    await p.goto(url("read/"+title+".html"));
    await fits(p,title+"-320");
    assert.equal(await p.locator("article h1").count(),1);
  }
  const f1=issueById("20261215-tools-early/F1");
  await p.goto(home+"#issues?batch=20261215-tools-early&q=F1&open="+encodeURIComponent(f1.uid));
  await p.waitForSelector(".issue[open]");
  assert.equal(await p.locator(".issue[open]").getAttribute("data-key"),f1.uid);
  await p.locator(".issue[open]").getByText("后续复核原文").click();
  await landed(p,f1.historical.line);
  await p.goto(url(issueById("20260911-office/D9").url.split("#")[0]));
  for(const code of ["D8","D9"])assert.equal(await p.locator("aside .pills a").getByText(code,{exact:true}).count(),1);
  await p.setViewportSize({width:1280,height:855});
  await p.goto(url(reportById("20261214-ai-reviews").documents[1].page));
  assert((await p.locator(".literal table").count())>0);
  await fits(p,"pasted-table");
  await screenshot(p,"pasted-table");
  await p.setViewportSize({width:320,height:785});
  let readers=0;
  for (const b of catalog.batches){
    for(const doc of b.documents){
     if(!doc.page.startsWith("read/"))continue;
     await p.goto(url(doc.page));
     assert((await p.locator("article").innerText()).trim().length>0,doc.page);
     await fits(p,doc.page);
     readers++;
    }
  }
  await p.goto(home);
  await p.setViewportSize({width:1440,height:980});
  const featured=await p.locator(".hero .primary").getAttribute("href");
  assert.equal(featured,catalog.batches[0].entry);
  if(featured===reportById("20261218-full").entry){
    await p.locator(".hero .primary").click();
    await p.waitForURL("**/overview.html");
  }else{
    await p.goto(url(reportById("20261218-full").entry));
  }
  assert((await p.locator("h1").innerText()).includes("汇总"));
  await p.goto(url(reportById("20261218-full").nativeIndex)+"#BANK-12");
  await p.waitForSelector("#BANK-12[open]");
  const pair=issueById("20261211-perf/D01").native.split("#");
  await p.goto(url(pair[0])+"#"+pair[1]);
  assert((await p.locator("#"+pair[1]).innerText()).includes("D01"));
  console.log(JSON.stringify({browser:browser.version(),widths,readers,guides:guideCount,viewportErrors,problemCount:problems.length,problems:[...new Set(problems)].slice(0,6)}));
  assert.equal(viewportErrors.length,0);
  assert.equal(problems.length,0);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
