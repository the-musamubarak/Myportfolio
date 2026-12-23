/* Draws every figure with D3. Runs in the page opened by render.js; data arrives in window.D */
const {R,gen,monthly,countries,world}=D, INK='#132238', MUTE='#5b6878', GRID='#e4e9ef', BLUE='#1f6fd1', ORANGE='#e07a1f', TEAL='#0e9384', PALE='#d5e4f8';
const W=760, f0=d3.format(',.0f'), f1=d3.format('.1f');
function fig(id,h,title,sub){
  const s=d3.select('body').append('svg').attr('id',id).attr('width',W).attr('height',h).attr('viewBox',`0 0 ${W} ${h}`);
  s.append('rect').attr('width',W).attr('height',h).attr('fill','#fff');
  T(s,16,30,title,{size:20,weight:700}); T(s,16,54,sub,{size:14,fill:MUTE}); return s}
function T(g,x,y,t,o={}){return g.append('text').attr('x',x).attr('y',y).text(t).attr('font-size',o.size||14).attr('font-weight',o.weight||400).attr('fill',o.fill||INK).attr('text-anchor',o.a||'start')}
function yGrid(g,y,x0,x1,ticks,fmt=f0){ticks.forEach(t=>{g.append('line').attr('x1',x0).attr('x2',x1).attr('y1',y(t)).attr('y2',y(t)).attr('stroke',t===0?'#9aa7b5':GRID);T(g,x0-8,y(t)+5,fmt(t),{size:13,fill:MUTE,a:'end'})})}
function grad(s,id,c,a,b){const l=s.append('defs').append('linearGradient').attr('id',id).attr('x2',0).attr('y2',1);l.append('stop').attr('stop-color',c).attr('stop-opacity',a);l.append('stop').attr('offset',1).attr('stop-color',c).attr('stop-opacity',b)}
const line=(g,d,x,y,c)=>g.append('path').attr('d',d3.line(x,y).curve(d3.curveMonotoneX)(d)).attr('fill','none').attr('stroke',c).attr('stroke-width',2.5).attr('stroke-linecap','round').attr('stroke-linejoin','round');
const dot=(g,x,y,c,r=5.5)=>g.append('circle').attr('cx',x).attr('cy',y).attr('r',r).attr('fill',c).attr('stroke','#fff').attr('stroke-width',2);
const ref=(g,x1,x2,y1,y2)=>g.append('line').attr('x1',x1).attr('x2',x2).attr('y1',y1).attr('y2',y2).attr('stroke',MUTE).attr('stroke-width',1.5).attr('stroke-dasharray','6 4');
const hbar=(g,x,y,w,h,c)=>{const r=Math.min(4,w/2);g.append('path').attr('d',`M${x},${y}h${w-r}a${r},${r} 0 0 1 ${r},${r}v${h-2*r}a${r},${r} 0 0 1 ${-r},${r}h${r-w}z`).attr('fill',c)};

/* 1 generation and generation per person */
{const s=fig('fig1_generation',370,'More electricity, but no more for each person','Nigeria, 2000 to 2025');
 const n=gen.filter(d=>d.country==='Nigeria').map(d=>({y:+d.year,g:+d.electricity_generation,p:+d.per_capita_electricity}));
 [['g','Total generated (TWh a year)',[0,10,20,30,40,50],BLUE,56,d=>f1(d)],['p','Generated per person (kWh a year)',[0,50,100,150,200],TEAL,436,d=>f0(d)]].forEach(([k,t,tk,c,x0,fm])=>{
  const x=d3.scaleLinear([2000,2025],[x0,x0+280]),y=d3.scaleLinear([0,tk.at(-1)],[325,118]);T(s,x0-40,92,t,{weight:600});yGrid(s,y,x0,x0+280,tk);
  grad(s,'g1'+k,c,.32,.02);s.append('path').attr('d',d3.area(d=>x(d.y),y(0),d=>y(d[k])).curve(d3.curveMonotoneX)(n)).attr('fill',`url(#g1${k})`);line(s,n,d=>x(d.y),d=>y(d[k]),c);
  [2000,2005,2010,2015,2020,2025].forEach(v=>T(s,x(v),348,v,{size:13,fill:MUTE,a:'middle'}));
  [2015,2025].forEach(v=>{const d=n.find(q=>q.y===v);dot(s,x(v),y(d[k]),c);T(s,x(v)+(v===2025?4:-9),y(d[k])-(v===2025?13:9),fm(d[k]),{weight:700,a:'end'})})})}

/* 2 one car = 23 people */
{const s=fig('fig2_people',300,'One electric car uses as much electricity as 23 Nigerians','A year of average driving, compared with electricity generated per person in 2025');
 const g=s.append('g').attr('transform','translate(20,108)');grad(s,'car',BLUE,1,.82);
 g.append('path').attr('d','M8,78 q0,-24 24,-27 l22,-4 q20,-31 52,-31 h34 q28,0 48,30 l28,6 q20,4 20,24 v8 q0,8 -8,8 h-212 q-8,0 -8,-8z').attr('fill','url(#car)');
 g.append('path').attr('d','M66,47 q15,-20 40,-20 h8 v20z M124,27 h16 q19,0 34,20 h-50z').attr('fill','#eaf2fd');
 [60,186].forEach(x=>{g.append('circle').attr('cx',x).attr('cy',93).attr('r',21).attr('fill',INK).attr('stroke','#fff').attr('stroke-width',4);g.append('circle').attr('cx',x).attr('cy',93).attr('r',8).attr('fill','#c9d4e0')});
 g.append('path').attr('d','M124,52 l-16,22 h12 l-5,17 19,-25 h-12 l7,-14z').attr('fill','#ffd166');
 T(s,142,254,`${f0(R.gen_kwh)} kWh`,{size:22,weight:700,a:'middle'});T(s,142,276,'for one electric car',{fill:MUTE,a:'middle'});T(s,296,172,'=',{size:40,weight:600,fill:MUTE,a:'middle'});
 for(let i=0;i<23;i++){const x=348+(i%12)*33,y=108+Math.floor(i/12)*62;s.append('circle').attr('cx',x).attr('cy',y).attr('r',7.5).attr('fill',TEAL);s.append('path').attr('d',`M${x-11},${y+37}v-14a11,11 0 0 1 22,0v14a3,3 0 0 1 -3,3h-16a3,3 0 0 1 -3,-3z`).attr('fill',TEAL)}
 T(s,530,254,`23 people × ${f0(R.growth.pc2025)} kWh`,{size:22,weight:700,a:'middle'});T(s,530,276,'average electricity generated per person',{fill:MUTE,a:'middle'})}

/* 3 monthly margin */
{const s=fig('fig4_margin',390,'The grid has spare capacity on paper, but not much','Average megawatts in each month of 2025');
 const m=monthly.map((d,i)=>({i,m:d.month,a:+d.available_mw,g:+d.generated_mwh_per_h})),x=d3.scaleLinear([0,11],[70,590]),y=d3.scaleLinear([0,6000],[345,85]);yGrid(s,y,60,600,[0,1000,2000,3000,4000,5000,6000]);
 grad(s,'g3',BLUE,.2,.03);const C=d3.curveMonotoneX;
 s.append('path').attr('d',d3.area(d=>x(d.i),y(0),d=>y(d.g)).curve(C)(m)).attr('fill','url(#g3)');s.append('path').attr('d',d3.area(d=>x(d.i),d=>y(d.g),d=>y(d.a)).curve(C)(m)).attr('fill',ORANGE).attr('opacity',.24);
 line(s,m,d=>x(d.i),d=>y(d.a),ORANGE);line(s,m,d=>x(d.i),d=>y(d.g),BLUE);m.forEach(d=>T(s,x(d.i),368,d.m,{size:13,fill:MUTE,a:'middle'}));
 [[2,'smallest gap'],[7,'largest gap']].forEach(([i,t])=>{const d=m[i];s.append('line').attr('x1',x(i)).attr('x2',x(i)).attr('y1',y(d.a)+4).attr('y2',y(d.g)-4).attr('stroke',INK).attr('stroke-width',1.5);dot(s,x(i),y(d.a),ORANGE,5);dot(s,x(i),y(d.g),BLUE,5);T(s,x(i),y(d.g)+24,f0(d.a-d.g)+' MW',{weight:700,a:'middle'});T(s,x(i),y(d.g)+41,t,{size:13,fill:MUTE,a:'middle'})});
 const e=m[11];dot(s,x(11),y(e.a),ORANGE);dot(s,x(11),y(e.g),BLUE);T(s,612,y(e.a)-2,'Available',{weight:600});T(s,612,y(e.a)+16,'average 5,398',{size:13,fill:MUTE});T(s,612,y(e.g)+8,'Generated',{weight:600});T(s,612,y(e.g)+26,'average 4,476',{size:13,fill:MUTE})}

/* 4 share of cars */
{const s=fig('fig3_fleet',385,'Replacing every private vehicle would take half of the grid’s output','Electricity needed as a share of 2025 grid generation. Lines show the middle 90% of simulations');
 const d=R.fleet,x=d3.scaleLinear([0,100],[190,735]),y=d3.scaleBand(d.map(q=>q.share),[84,340]).padding(.45);
 [0,20,40,60,80].forEach(t=>{s.append('line').attr('x1',x(t)).attr('x2',x(t)).attr('y1',84).attr('y2',340).attr('stroke',t?GRID:'#9aa7b5');T(s,x(t),362,t+'%',{size:13,fill:MUTE,a:'middle'})});
 d.forEach(q=>{const c=y(q.share)+y.bandwidth()/2,k=q.evs/1e6;hbar(s,x(0),y(q.share),x(q.pct)-x(0),y.bandwidth(),BLUE);
  const a=x(R.sim.p5*k),b=x(R.sim.p95*k);if(q.share>=10){s.append('path').attr('d',`M${a},${c}H${b}M${a},${c-6}v12M${b},${c-6}v12`).attr('stroke',INK).attr('stroke-width',1.6).attr('fill','none')}
  T(s,178,c-2,q.share+'% of vehicles',{weight:600,a:'end'});T(s,178,c+15,q.evs>1e6?(q.evs/1e6).toFixed(1)+' million':f0(Math.round(q.evs/1e3))+',000',{size:13,fill:MUTE,a:'end'});
  T(s,(q.share>=10?b:x(q.pct))+9,c+5,(q.pct<10?f1(q.pct):f0(q.pct))+'%',{weight:700});if(q.share>=10)T(s,b+(q.pct<10?52:48),c+5,`(${f0(R.sim.p5*k)} to ${f0(R.sim.p95*k)}%)`,{size:13,fill:MUTE})})}

/* 5 charging pattern */
{const s=fig('fig5_timing',360,'The time of charging decides how hard the grid is hit','Extra demand from one million electric cars over a day (MW). Simulated from the author’s assumptions');
 [['evening','Plugged in after work',ORANGE],['day','Shared across 9am to 4pm',TEAL],['night','Shared across 10pm to 6am',BLUE]].forEach(([k,t,c],i)=>{
  const x0=54+i*240,x=d3.scaleLinear([0,24],[x0,x0+196]),y=d3.scaleLinear([0,3000],[305,118]),v=R.profile[k],p=v.map((q,j)=>[j/4,q]).concat([[24,v[0]]]),cv=k==='evening'?d3.curveBasis:d3.curveStepAfter;
  T(s,x0,88,t,{weight:600});[0,1000,2000,3000].forEach(q=>{s.append('line').attr('x1',x0).attr('x2',x0+196).attr('y1',y(q)).attr('y2',y(q)).attr('stroke',q?GRID:'#9aa7b5');if(!i)T(s,x0-6,y(q)+5,f0(q),{size:13,fill:MUTE,a:'end'})});
  grad(s,'g5'+k,c,.55,.12);s.append('path').attr('d',d3.area(d=>x(d[0]),y(0),d=>y(d[1])).curve(cv)(p)).attr('fill',`url(#g5${k})`);s.append('path').attr('d',d3.line(d=>x(d[0]),d=>y(d[1])).curve(cv)(p)).attr('fill','none').attr('stroke',c).attr('stroke-width',2.5);
  ref(s,x0,x0+196,y(R.margin_mw),y(R.margin_mw));const pk=R.peak_mw[k],at={evening:19.8,day:12.5,night:3}[k];T(s,x(at),y(pk)-10,f0(Math.round(pk/10)*10)+' MW',{weight:700,a:'middle'});
  if(!i)T(s,x0+4,y(R.margin_mw)-7,'Average gap 922 MW',{size:13,fill:MUTE});
  [[6,'6am'],[12,'12pm'],[18,'6pm']].forEach(([h,l])=>T(s,x(h),327,l,{size:13,fill:MUTE,a:h?'middle':'start'}))})}

/* 6 supply bands */
{const s=fig('fig6_bands',350,'Homes with only four hours of supply cannot charge an average car','Energy an ordinary 2.3 kW socket could add each day while the car is at home (kWh)');
 const x=d3.scaleLinear([0,30],[230,700]),y=d3.scaleBand(R.bands.map(q=>q.band),[104,310]).padding(.42);
 [0,10,20,30].forEach(t=>{s.append('line').attr('x1',x(t)).attr('x2',x(t)).attr('y1',104).attr('y2',310).attr('stroke',t?GRID:'#9aa7b5');T(s,x(t),332,t,{size:13,fill:MUTE,a:'middle'})});
 R.bands.forEach(q=>{const c=y(q.band)+y.bandwidth()/2;hbar(s,x(0),y(q.band),x(q.kwh)-x(0),y.bandwidth(),q.kwh<R.day_kwh?ORANGE:TEAL);T(s,20,c+5,'Band '+q.band,{weight:600});T(s,218,c+5,`at least ${q.hours} hours a day`,{size:13,fill:MUTE,a:'end'});T(s,x(q.kwh)+9,c+5,f1(q.kwh),{weight:700})});
 ref(s,x(R.day_kwh),x(R.day_kwh),92,310);T(s,x(R.day_kwh),86,`Needed for average driving: ${f1(R.day_kwh)} kWh`,{size:13,fill:MUTE,a:'middle'})}

/* 7 uncertainty */
{const s=fig('fig7_uncertainty',375,'Distance driven is the biggest unknown','Share of 2025 grid generation needed for one million electric cars');
 T(s,16,88,'Changing one input at a time',{weight:600});T(s,450,88,'Changing all three together',{weight:600});
 const x=d3.scaleLinear([0,20],[130,385]),b=R.per_million_pct,rows=[['Distance','4,260 to 29,595 km','km'],['Electricity use','15.9 to 24.5 kWh','kwh'],['Grid losses','10% to 23.9%','loss']];
 [0,5,10,15,20].forEach(t=>{s.append('line').attr('x1',x(t)).attr('x2',x(t)).attr('y1',104).attr('y2',318).attr('stroke',GRID);T(s,x(t),342,t+'%',{size:13,fill:MUTE,a:'middle'})});
 rows.forEach(([n,r,k],i)=>{const y=126+i*70,[lo,hi]=R.sensitivity[k];s.append('rect').attr('x',x(lo)).attr('y',y).attr('width',x(b)-x(lo)-1).attr('height',22).attr('rx',4).attr('fill',TEAL);s.append('rect').attr('x',x(b)+1).attr('y',y).attr('width',x(hi)-x(b)-1).attr('height',22).attr('rx',4).attr('fill',ORANGE);
  T(s,16,y+15,n,{size:13,weight:600});T(s,16,y+33,r,{size:12,fill:MUTE});T(s,x(lo)-6,y+16,f1(lo),{size:13,weight:700,a:'end'});T(s,x(hi)+6,y+16,f1(hi),{size:13,weight:700})});
 s.append('line').attr('x1',x(b)).attr('x2',x(b)).attr('y1',104).attr('y2',318).attr('stroke',INK).attr('stroke-width',1.5);
 const h=R.sim.hist,X=d3.scaleLinear([0,24],[450,745]),Y=d3.scaleLinear([0,d3.max(h)],[318,136]),bw=X(.5)-X(0);
 h.forEach((v,i)=>{const m=i/2+.25;if(v)s.append('rect').attr('x',X(i/2)+.75).attr('y',Y(v)).attr('width',bw-1.5).attr('height',318-Y(v)).attr('fill',m>R.sim.p5&&m<R.sim.p95?BLUE:'#a9c8f0')});
 s.append('line').attr('x1',450).attr('x2',745).attr('y1',318).attr('y2',318).attr('stroke','#9aa7b5');[0,5,10,15,20].forEach(t=>T(s,X(t),342,t+'%',{size:13,fill:MUTE,a:'middle'}));
 ref(s,X(R.sim.p50),X(R.sim.p50),126,318);T(s,X(R.sim.p50),118,`Median ${f1(R.sim.p50)}%`,{weight:700,a:'middle'});T(s,597,364,`Dark bars: middle 90%, from ${f1(R.sim.p5)}% to ${f1(R.sim.p95)}%`,{size:13,fill:MUTE,a:'middle'})}

/* 8 map */
{const s=fig('fig8_africa',610,'The same cars would strain some African grids far more than others','Electricity for one electric car per 100 people, as a share of what each country generates');
 const by=new Map(countries.map(d=>[d.country,+d.pct])),fix={'Dem. Rep. Congo':'Democratic Republic of Congo','Central African Rep.':'Central African Republic','Eq. Guinea':'Equatorial Guinea','S. Sudan':'South Sudan',"Côte d'Ivoire":"Cote d'Ivoire",'eSwatini':'Eswatini','São Tomé and Principe':'Sao Tome and Principe','Cabo Verde':'Cape Verde','Somaliland':'Somalia'};
 const box=new Set([...by.keys(),'Lesotho','W. Sahara']);const F=topojson.feature(world,world.objects.countries).features.filter(d=>box.has(fix[d.properties.name]||d.properties.name));
 window.matched=new Set(F.map(d=>fix[d.properties.name]||d.properties.name));
 const main={type:'FeatureCollection',features:F.filter(d=>!['Cabo Verde','Mauritius','Seychelles'].includes(d.properties.name))};
 const pr=d3.geoMercator().fitExtent([[215,70],[748,598]],main),path=d3.geoPath(pr),col=d3.scaleThreshold([5,10,25,50],['#cfe2f8','#8dbbef','#4a8fe0','#1f5fb4','#0f3568']);
 s.append('g').selectAll('path').data(main.features).join('path').attr('d',path).attr('fill',d=>{const v=by.get(fix[d.properties.name]||d.properties.name);return v==null?'#e3e6ea':col(v)}).attr('stroke','#fff').attr('stroke-width',1);
 const ng=F.find(d=>d.properties.name==='Nigeria');s.append('path').attr('d',path(ng)).attr('fill','none').attr('stroke',ORANGE).attr('stroke-width',3).attr('stroke-linejoin','round');
 const [nx,ny]=path.centroid(ng);s.append('path').attr('d',`M${nx-6},${ny+14}L196,372`).attr('stroke',INK).attr('stroke-width',1.3);dot(s,nx-6,ny+14,ORANGE,5);T(s,16,368,'Nigeria 23%',{size:20,weight:700});T(s,16,390,`${R.africa.rank}nd lowest of ${R.africa.n}`,{fill:MUTE});T(s,16,409,`Median country ${f0(R.africa.median)}%`,{fill:MUTE});
 [['Egypt',''],['South Africa',''],['Algeria',''],['Ethiopia',''],['Chad','']].forEach(([n])=>{const d=F.find(q=>q.properties.name===n),v=by.get(n);let [x,y]=path.centroid(d);if(n==='South Africa'){x-=14;y+=10}const c=v>=10?'#fff':INK;T(s,x,y,n,{size:12,weight:600,fill:c,a:'middle'});T(s,x,y+15,(v<10?f1(v):f0(v))+'%',{size:12,fill:c,a:'middle'})});
 {const [kx,ky]=path.centroid(F.find(q=>q.properties.name==='Kenya'));s.append('path').attr('d',`M${kx+4},${ky+4}L${kx+48},${ky+38}`).attr('stroke',INK);dot(s,kx+4,ky+4,INK,3.5);T(s,kx+52,ky+44,'Kenya 17%',{size:12,weight:600})}
 T(s,16,452,'Share needed',{weight:600});[['Under 5%','#cfe2f8'],['5% to 10%','#8dbbef'],['10% to 25%','#4a8fe0'],['25% to 50%','#1f5fb4'],['50% or more','#0f3568'],['No data','#e3e6ea']].forEach(([l,c],i)=>{s.append('rect').attr('x',16).attr('y',464+i*22).attr('width',18).attr('height',15).attr('rx',3).attr('fill',c);T(s,42,476+i*22,l,{size:13})})}
document.fonts.ready.then(()=>window.done=true);
