const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("index.html","utf8");
const ctx = {};
vm.runInNewContext(source.slice(source.indexOf("  const label=o"),source.indexOf("  const tile="))+
  source.slice(source.indexOf("  function requestRows"),source.indexOf("  function showRequests")),ctx);
const registry={clinics:["A","B","C","D","E"],days:{today:[
  ["Ёж ООО",[0],"","","Отдел А","",""],["ЕЖ ООО",[1],"","","Отдел Б","",""],
  ["Дубль",[1],"","","А","",""],["Дубль",[1],"","","Б","",""],
  ["Аренда",[1],"","","Отдел Б","","Аванс"]
]}};
const rows=ctx.requestRows({orgs:[{org:"АМИ КЛИНИК СЕВЕР",rows:[
  ["еж  ООО",500,100],["Дубль",400,0],["Аренда",300,0],["Ёж ООО_услуги",200,0],
  ["Прочее",100,0],["Долг",0,500]
]}]},registry);
assert.equal(rows.length,5);
assert.equal(rows.reduce((v,r)=>v+r.p,0),1500);
assert.equal(rows[0].owner,"Отдел Б");
assert.equal(rows[0].flags[0],"ready");
assert.equal(rows[1].owner,"");
assert.equal(rows[2].flags[0],"basis");
assert.equal(rows[3].flags[0],"match");
assert.equal(rows[4].owner,"");
