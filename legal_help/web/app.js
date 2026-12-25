'use strict';
const $ = id => document.getElementById(id);
const paths = {
 scales:'M12 3v17M5 21h14M8 18h8M3 7l9-2 9 2M5 7l-4 8h8L5 7M1 15q4 5 8 0M19 7l-4 8h8l-4-8M15 15q4 5 8 0',
 bookmark:'M5 4q0-2 2-2h10q2 0 2 2v18l-7-5-7 5z',
 phone:'M5 3h4l1 5-3 2q2 5 7 7l2-3 5 1v4q0 3-4 2A18 18 0 013 7q-1-4 2-4z',
 search:'M18 10.5a7.5 7.5 0 11-15 0 7.5 7.5 0 0115 0M16 16l6 6',
 arrow:'M3 12h18m-7-7 7 7-7 7',diagonal:'M5 19 19 5M6 5h13v13',
 info:'M22 12a10 10 0 11-20 0 10 10 0 0120 0M12 11v6m0-10v.5',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 018 0v3m-4 5v2',
 headset:'M3 14v-3a9 9 0 0118 0v6q0 4-5 4h-4M3 12h4v6H4q-1 0-1-2zM21 12h-4v6h4',
 close:'M5 5l14 14M5 19 19 5',
 family:'M11 8a4 4 0 11-8 0 4 4 0 018 0M1 21v-2q0-5 6-5t6 5v2M20 9a3 3 0 11-6 0 3 3 0 016 0M15 15q7-1 7 5v1',
 home:'M2 11 12 2l10 9M5 9v12h14V9M10 21v-8h4v8',
 work:'M3 7h18q1 0 1 2v10q0 1-2 1H4q-2 0-2-1V9q0-2 1-2M8 7V4h8v3M2 11q10 5 20 0M12 12v4',
 paper:'M6 2h8l5 5v15H5V2zM14 2v6h5M8 12h8M8 16h6',
 shield:'M12 2q5 3 9 3v6q0 7-9 11-9-4-9-11V5q4 0 9-3M8 12l3 3 5-6',
 land:'M3 5l6-3 6 3 6-3v17l-6 3-6-3-6 3zM9 2v17M15 5v17'
};
function node(tag, text, cls) {
 const el=document.createElement(tag);
 if(text) el.textContent=text;
 if(cls) el.className=cls;
 return el;
}
function icon(name){
 const span=node('span');
 span.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+paths[name]+'"/></svg>';
 return span;
}
document.querySelectorAll('[data-icon]').forEach(s=>s.append(icon(s.dataset.icon)));
const topics=[
 ['Family law','family',['Guardians and Wards Act custody of minor','Muslim Family Laws Ordinance divorce notice','Marriage registration']],
 ['Housing','home',['Landlord and tenant rent','Transfer of Property Act lease notice','Eviction of tenant']],
 ['Employment','work',['Payment of wages','Dismissal of employee','Compensation for injury at work']],
 ['Contracts','paper',['Contract Act breach compensation','Contract Act free consent','Contract Act agreement void']],
 ['Criminal law','shield',['Penal Code theft','Code of Criminal Procedure arrest without warrant','Code of Criminal Procedure bail']],
 ['Land & property','land',['Transfer of Property Act sale','Registration Act immovable property','Succession Act inheritance']]
];
function popup(title,...parts){
 $('title').textContent=title;
 $('detail').replaceChildren(...parts);
 $('modal').showModal();
 $('modal').scrollTop=0;
}
function link(text,url,cls){
 const a=node('a',text,cls);a.href=url;
 if(url.startsWith('https:')){a.target='_blank';a.rel='noopener noreferrer';a.append(icon('diagonal'))}
 return a;
}
const p=t=>node('p',t);
$('close').onclick=()=>$('modal').close();
$('aid').onclick=$('call').onclick=()=>popup('Speak to legal aid',
 p('For personal guidance, call the national legal aid helpline in Bangladesh. This app does not connect you to a lawyer directly.'),
 link('Call 16699','tel:16699','solid'),link('Legal aid office','https://nlaso.portal.gov.bd/'),
 p('Before you call, note what happened, important dates, documents you have and any deadlines. Ask what assistance is available in your district.'),
 p('If you are in immediate danger, contact local emergency services.'));
$('about').onclick=()=>popup('About AinPath',
 p('AinPath searches the Legal-RAG-BD collection of Bangladesh laws by keyword. Try a few English terms, an Act name or a section number.'),
 p('Matches are excerpts from a local snapshot. They may be incomplete, outdated or unrelated to your circumstances. Check the official text and consult a qualified lawyer before acting.'),
 p('Keyword searches are local. Case help sends your description and excerpts to Groq with your consent. Avoid sensitive details. Only bookmarks are saved by the app. External links open third-party sites.'),
 link('Browse Bangladesh Laws','https://bdlaws.minlaw.gov.bd/'));
function promptButton(text,search=text){
 const b=node('button',text,'prompt');b.append(icon('arrow'));
 b.onclick=()=>{$('modal').close();run(search)};
 return b;
}
for(const [title,name,queries] of topics){
 const btn=node('button',title,'topic');btn.prepend(icon(name));
 btn.onclick=()=>popup(title,p('Choose a search to explore related sections.'),...queries.map(q=>promptButton(q)));
 $('topics').append(btn);
}
for(const pair of [
 ['What happens if someone breaks a contract?','Contract Act compensation for breach of contract'],
 ['When can the police arrest someone without a warrant?','Code of Criminal Procedure arrest without warrant'],
 ['How is guardianship of a child decided?','Guardians and Wards Act appointment guardian minor'],
 ['What notice is needed to end a lease?','Transfer of Property Act lease notice']]){
 $('popular').append(promptButton(...pair));
}
let saved=[], ticket=0;
try{
 const data=JSON.parse(localStorage.getItem('ainpath-v1'));
 if(Array.isArray(data))saved=data.filter(x=>typeof x==='string').slice(0,100);
}catch{}
const updateCount=()=>$('count').textContent=saved.length?'('+saved.length+')':'';
updateCount();
function result(r){
 const card=node('article'), head=node('div'), book=node('button');
 const title=r.title.replace(/^\d+(?=The )/,'')+(r.section?' · Section '+r.section:'');
 function mark(){
  const active=saved.includes(r.id);
  book.setAttribute('aria-pressed',active);
  book.title=(active?'Remove from saved':'Save section');
  book.setAttribute('aria-label',book.title+' '+title);
 }
 mark();book.append(icon('bookmark'));
 book.onclick=()=>{
  const next=saved.includes(r.id)?saved.filter(id=>id!==r.id):[r.id,...saved];
  if(next.length>100)return popup('Saved list full',p('Remove a saved section before adding another.'));
  try{localStorage.setItem('ainpath-v1',JSON.stringify(next))}
  catch{return popup('Storage unavailable',p('Allow browser storage to save sections.'))}
  saved=next;updateCount();mark();if(location.hash==='#saved')route();
 };
 head.append(node('h3',title),book);
 const more=node('button','Read full section');more.append(icon('arrow'));
 more.onclick=()=>popup(title,p('Local text may omit context or amendments. Confirm the section number, jurisdiction and current wording.'),
 link(r.url?'Open source Act':'Find official text',r.url||'https://bdlaws.minlaw.gov.bd/'),
 node('p',r.body,'text'),node('small',r.id));
 card.append(head,p(r.body.slice(0,300)+(r.body.length>300?'…':'')),more);
 return card;
}
function show(view){
 $('case').hidden=view!=='case';
 document.querySelector('.hero').hidden=view==='case';
 $('home').hidden=view!=='home';$('list').hidden=view==='home'||view==='case';
 document.querySelector('.hero').classList.toggle('compact',view!=='home');
 document.querySelectorAll('nav a').forEach(a=>{
  if(a.hash==='#'+view)a.setAttribute('aria-current','page');
  else a.removeAttribute('aria-current');
 });
 window.scrollTo(0,0);
}
async function load(view,q){
 const current=++ticket;
 show(view);
 $('heading').textContent=view==='saved'?'Saved sections':'Search results';
 $('note').textContent=view==='saved'?'Stored in this browser only.':'Possible keyword matches. Check each Act’s scope and current wording before relying on it.';
 $('rows').textContent='Looking up sections…';
 try{
  const response=await fetch(view==='saved'?'/saved':'/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(q)});
  const rows=await response.json();
  if(ticket!==current)return;
  if(!response.ok){$('rows').textContent=rows.error||'Please reload and try again.';return}
  $('rows').replaceChildren(...rows.map(result));
  if(!rows.length)$('rows').textContent=view==='saved'?'No saved sections yet. Use the bookmark on a search result to save it.':'No matches. Try a shorter topic or a different Act name.';
 }catch{if(ticket===current)$('rows').textContent='Cannot reach the local search service. Check that AinPath is running.'}
}
function run(q){
 $('query').value=q;
 if(location.hash!=='#search')location.hash='search';
 else load('search',q);
}
function route(){
 ++ticket;
 if(location.hash==='#case'){show('case');configure()}
 else if(location.hash==='#saved')load('saved',saved);
 else if(location.hash==='#search'&&$('query').value.trim())load('search',$('query').value.trim());
 else{$('query').value='';$('rows').replaceChildren();show('home')}
}
$('form').onsubmit=e=>{e.preventDefault();if($('query').value.trim())run($('query').value.trim())};

const draft=$('scenario'), responseBox=$('response');
let ready=false, pending=false;
function blank(){
 responseBox.replaceChildren(icon('scales'), node('h3','How this works'),
  p('AI suggests search terms, then AinPath searches its local collection of Bangladesh laws.'),
  p('If the retrieved text supports an explanation, you’ll see it here with the original excerpts. You may be asked for more details instead.'),
  p('For sensitive matters, use local search or speak directly to legal aid.'));
}
function refresh(){
 $('length').textContent=draft.value.length+' / 2400';
 $('ask').disabled=pending||!ready;
}
async function configure(){
 try{
  const r=await fetch('/configuration');
  ready=r.ok&&(await r.json()).configured;
  $('config').textContent=ready?'Uses Groq · Up to two API requests per submission.':'Add GROQ_API_KEY to the project .env file, then reload this page. Never paste the key into your case.';
 }catch{ready=false;$('config').textContent='Cannot reach the local app. Restart AinPath.'}
 refresh();
}
function edit(){
 $('consent').checked=false;
 blank();refresh();
}
draft.oninput=edit;
$('support').onclick=$('aid').onclick;
$('example').onclick=()=>{
 if(draft.value && !confirm('Replace the current case with the example?'))return;
 draft.value='In Bangladesh, I agreed in writing to buy equipment for my shop. The supplier missed the delivery date and I paid more for a replacement. What does the law say about compensation for breach of contract?';
 edit();draft.focus();
};
$('clear').onclick=()=>{draft.value='';edit();draft.focus()};
function displayCase(data){
 const title={answer:'What the sources suggest',clarify:'One more detail',uncertain:'Insufficient evidence'};
 responseBox.replaceChildren(node('h3',title[data.outcome]));
 data.points.forEach(({text,source,excerpt},i)=>{
  const ref=node('details');
  const label=source.title.replace(/^\d+(?=The )/,'')+' · Section '+source.section;
  ref.append(node('summary','['+(i+1)+'] '+label),node('blockquote',excerpt),
    link('Check the official Act',source.url));
  ref.open=true;
  const full=node('button','Read full local section');
  full.onclick=()=>popup(label,node('p',source.body,'text'),link('Open source Act',source.url));
  ref.append(full);
  responseBox.append(p(text),ref);
 });
 if(data.question){
  const follow=node('button','Add details to my case');
  follow.onclick=()=>{draft.focus();draft.setSelectionRange(draft.value.length,draft.value.length)};
  responseBox.append(p(data.question),follow);
 }
 responseBox.append(node('h4','What remains uncertain'),p(data.limitation));
}
$('caseForm').onsubmit=async e=>{
 e.preventDefault();
 if(pending||!ready||!$('consent').checked)return;
 const payload=JSON.stringify({scenario:draft.value,consent:true});
 pending=true;refresh();
 for(const el of [draft,$('clear'),$('example'),$('consent')])el.disabled=true;
 responseBox.setAttribute('aria-busy','true');
 responseBox.replaceChildren(node('h3','Reviewing your case…'),p('Searching for relevant sections and checking the references.'));
 try{
  const r=await fetch('/case',{method:'POST',headers:{'Content-Type':'application/json'},body:payload});
  const data=await r.json();
  if(r.ok)displayCase(data);
  else responseBox.replaceChildren(node('h3','Unable to provide an answer'),p(data.error||'Please reload and try again.'),link('Search locally','#home'));
 }catch{
  responseBox.replaceChildren(node('h3','Connection interrupted'),p('No verified response was received. Check that the local app is running.'));
 }finally{
  for(const el of [draft,$('clear'),$('example'),$('consent')])el.disabled=false;
  $('consent').checked=false;
  pending=false;refresh();
  responseBox.setAttribute('aria-busy','false');
  if(location.hash==='#case'&&innerWidth<800)responseBox.scrollIntoView({block:'start'});
 }
};
blank();window.onhashchange=route;route();
