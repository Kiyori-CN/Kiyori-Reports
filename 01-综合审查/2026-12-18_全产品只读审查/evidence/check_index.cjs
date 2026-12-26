/* Offline smoke check of the report itself. No application usage or network. */
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const html=fs.readFileSync(path.join(__dirname,"../index.html"),"utf8");
const input=html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const state=JSON.parse(input);
const elements={};
function node(id) {
 let markup='';
 return {value:'',textContent:'',dataset:{}, options:[], callbacks:{},
     add(opt){this.options.push(opt)},setAttribute(k,v){this[k]=v},addEventListener(k,fn){this.callbacks[k]=fn},
     querySelectorAll(sel){
        if(sel==='button' && id==='nav')return [...markup.matchAll(/<button data-ch="(.*?)"/g)].map(m=>Object.assign(node('tab'),{dataset:{ch:m[1]}}))
        return [];
     },scrollIntoView(){},
     get innerHTML(){return markup},
     set innerHTML(v){
        markup=v;this.textContent=v.replace(/<[^>]*>/g,'');
        if(id==='view'){
           for(let key in state.items)delete elements[key];
           for(const m of v.matchAll(/<details id="([^"]+)"/g))elements[m[1]]=node(m[1]);
        }
     }
 };
}
for(const m of html.split('<script id="data"')[0].matchAll(/ id="([^"]+)"/g))elements[m[1]]=node(m[1]);
elements.data=Object.assign(node('data'),{textContent:input});
const ctx={document:{getElementById:k=>elements[k],createElement:()=>node('')},Option:function(s,v){this.text=s;this.value=v},window:node('win'),location:{hash:""},history:{}};
ctx.window.scrollTo=()=>{};
vm.createContext(ctx);
vm.runInContext(js,ctx,{timeout:5000});
const keys=()=>Object.keys(state.items).filter(k=>elements[k]);
assert.equal(keys().length,state.stats.items);
elements.q.value='WEB-01';elements.q.callbacks.input();assert.deepEqual(keys(),['WEB-01']);
elements.q.value='WebChatUploadQuotaStore';elements.q.callbacks.input();assert(keys().includes('BRIDGE-05'));
elements.clear.callbacks.click();
elements.priority.value='P1';elements.priority.callbacks.change();assert.equal(keys().length,state.stats.priority.P1);
elements.clear.callbacks.click();
for(const [n,g] of state.groups.entries()){
 elements.group.value=String(n);elements.group.callbacks.change();
 assert.deepEqual(keys().sort(),g[2].trim().split(/\s+/).sort());
}
elements.clear.callbacks.click();elements.chapter.value='05';elements.chapter.callbacks.change();assert(keys().includes('EXT-01'));assert(!keys().includes('WEB-01'));
ctx.location.hash='#PLAN-04';ctx.window.callbacks.hashchange();assert(elements['PLAN-04'].open);
elements.clear.callbacks.click();elements.mode.value='full';elements.mode.callbacks.change();assert(elements.view.innerHTML.includes('<table>'));assert.equal((elements.view.innerHTML.match(/<div class="para">/g)||[]).length,state.stats.items*5);
assert(!elements.view.innerHTML.includes('undefined'));assert(!elements.view.innerHTML.includes('\x1a'));
console.log('Report only: simulated DOM assertions passed. Items',state.stats.items,'groups',state.groups.length,'links', [...elements.view.innerHTML.matchAll(/href="/g)].length);
