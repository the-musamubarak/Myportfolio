// Draws the D3 figures and saves them as PNG. Needs: npm install d3@7 topojson-client world-atlas playwright
// Usage: node render.js <folder holding node_modules>
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');const M=path.resolve(process.argv[2]||'.','node_modules');
const csv=f=>{const[h,...r]=fs.readFileSync(__dirname+'/data/'+f,'utf8').trim().split('\n').map(l=>l.trim().split(','));return r.map(x=>Object.fromEntries(h.map((k,i)=>[k,x[i]])))};
const D={R:JSON.parse(fs.readFileSync(__dirname+'/data/results.json')),gen:csv('generation.csv'),monthly:csv('nerc_monthly_2025.csv'),countries:csv('countries.csv'),world:JSON.parse(fs.readFileSync(M+'/world-atlas/countries-50m.json'))};
(async()=>{const b=await chromium.launch(),p=await b.newPage({deviceScaleFactor:3,viewport:{width:800,height:900}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.setContent('<style>body{margin:0;font-family:Inter,Carlito,Arial,sans-serif}svg{display:block}</style><body></body>');
for(const f of ['d3/dist/d3.min.js','topojson-client/dist/topojson-client.min.js'])await p.addScriptTag({path:path.join(M,f)});
await p.evaluate(d=>{window.D=d},D);await p.addScriptTag({path:__dirname+'/charts.js'});await p.waitForFunction(()=>window.done);
console.log('no map shape:',await p.evaluate(()=>D.countries.map(c=>c.country).filter(c=>!matched.has(c))));
const out=await p.evaluate(()=>[...document.querySelectorAll('svg')].flatMap(s=>{const W=+s.getAttribute('width'),H=+s.getAttribute('height'),o=s.getBoundingClientRect();return[...s.querySelectorAll('text')].filter(t=>{const r=t.getBoundingClientRect();return r.left<o.left+2||r.right>o.left+W-2||r.bottom>o.top+H}).map(t=>s.id+': '+t.textContent)}));if(out.length)console.log('outside edge:',out);
for(const s of await p.$$('svg'))await s.screenshot({path:`${__dirname}/charts/${await s.getAttribute('id')}.png`});await b.close()})();
