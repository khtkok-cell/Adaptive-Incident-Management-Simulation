const $=s=>document.querySelector(s), root=$('#app')
let S,role,states,names,durations,defaults,scenarios,historyRows,tests,summary,job
let page=0,focus=0,resource='',pane=0,mode='complet',plot=0,playing=false,speed=10,charts=[],timer,pending=false
const pages=['Tableau de bord','Configuration','Simulation','Scénarios','Historique','Statistiques','Tests et validation']
const icons={
 pulse:'M2 12h5l3-9 4 18 3-9h5',home:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 tune:'M3 6h5m4 0h9M3 18h10m4 0h4M8 4h4v4H8zM13 16h4v4h-4z',play:'M6 4l14 8-14 8z',
 layers:'M12 3l10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5',
 history:'M3 12a9 9 0 1 0 2-6L3 8m0-5v5h5m4-1v6l4 2',
 chart:'M3 3v18h18M8 16v-5m5 5V5m5 11V8',test:'M6 3h12l2 3v15H4V6zM8 12l3 3 5-6',exit:'M10 3H4v18h6m-1-9h12m-5-5 5 5-5 5',
 user:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 6 0 0 1 16 0v2',
 server:'M3 4h18v6H3zM3 14h18v6H3zM6 7h2m-2 10h2',
 disk:'M3 14l3-10h12l3 10v6H3zM3 14h18M6 17h2',
 db:'M3 6a9 3 0 1 0 18 0 9 3 0 1 0-18 0M3 6v12a9 3 0 0 0 18 0V6M3 12a9 3 0 0 0 18 0',
 app:'M3 4h18v16H3zM3 9h18M6 6.5h1',lock:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3m-4 4v3',
 check:'M21 12a9 9 0 1 1-9-9m-4 9 4 4 9-11',alert:'M12 3L2 21h20zM12 9v4m0 4v.2',
 next:'M5 5l11 7-11 7zM19 5v14',pause:'M8 5v14M16 5v14',download:'M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4',
 arrow:'M4 12h16m-6-6 6 6-6 6',reset:'M3 12a9 9 0 1 0 2-6L3 8m0-5v5h5'
}
const icon=k=>`<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[k]}"/></svg>`
const esc=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const num=(n,d=2)=>n==null?'N/A':Number(n).toLocaleString('fr-FR',{maximumFractionDigits:d})
const time=t=>new Date((36000+Math.floor(t))*1000).toISOString().slice(11,19)
const pill=(s,c='blue')=>`<span class="pill ${c}">${s}</span>`
const btn=(s,code,cls='',ic='')=>`<button type="button" class="${cls}" onclick="${code}">${ic?icon(ic):''}${s}</button>`
const status=i=>pill(states[i.state],['warn','off','warn','warn','blue','blue','warn','bad','good'][i.state])
const priority=i=>pill('P'+i.priority,'p'+i.priority)
const titles={A:'Serveur A',B:'Serveur B',DA:'Disque A',DB:'Disque B',Base:'Base de données',Notes:'Notes',Portail:'Portail étudiant',Authentification:'Authentification',U01:'Compte U01',U02:'Compte U02'}
const label=i=>i.kind==='X'?'Alerte inconnue':titles[i.res]||i.res
const caption=i=>`INC-${String(i.id).padStart(2,'0')}`
const admin=()=>role==='Administrateur'
const scenario=()=>scenarios.find(x=>x.id===S.key)||{title:'Paramètres personnalisés',initial:'Configuration libre'}
const tabbar=(arr,index,fn)=>`<div class="tabbar">${arr.map((a,n)=>btn(a,`${fn}(${n})`,index===n?'current':'')).join('')}</div>`
const table=(head,body,top='')=>`<div class="card tablebox">${top}<table><thead><tr>${head.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${body||`<tr><td colspan="${head.length}">Aucun dossier à afficher.</td></tr>`}</tbody></table></div>`
const metric=(title,v,ic,c='blue',note='')=>`<div class="metric"><div class="bar">${title}<span class="dotbox ${c}">${icon(ic)}</span></div><strong>${v}</strong>${note?`<p>${note}</p>`:''}</div>`
const title=(name,sub,tools='')=>`<div class="bar title"><div><h1>${name}</h1><p>${sub}</p></div><div class="tools">${tools}</div></div>`
function toast(t){$('#toast').hidden=false;$('#toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('#toast').hidden=true,3800)}
async function api(url,b){
 const r=await fetch('/api/'+url,b?{method:'POST',headers:{'Content-Type':'application/json','X-Simulation':'1'},body:JSON.stringify(b)}:{})
 if(r.status===401){login();throw Error('Connexion requise ou identifiants incorrects')}
 if(!r.ok)throw Error((await r.json()).detail||'Action refusée')
 return r.json()
}
window.addEventListener('unhandledrejection',e=>{toast(e.reason.message);playing=false})
const brand=`<div class="brand"><i>${icon('pulse')}</i><div>Vigie<small>LABORATOIRE ENSMR</small></div></div>`
function login(){
 playing=false
 root.innerHTML=`<div class="login"><form id="login" class="card">${brand}<h2>Connexion à l’atelier</h2><p>Gestion adaptative des incidents informatiques</p><br><label>Compte local<select name="login"><option value="admin">Administrateur</option><option value="technicien">Technicien</option></select></label><label>Mot de passe<input type="password" name="password" required autocomplete="current-password"></label><button class="primary">Se connecter ${icon('arrow')}</button><small>Simulation locale sur infrastructure fictive</small></form></div>`
 $('#login').onsubmit=async e=>{e.preventDefault();await api('login',Object.fromEntries(new FormData(e.target)));await init()}
}
async function init(){
 S=await api('state');({role,states,names,durations,defaults}=S)
 scenarios=await api('scenarios');go(0)
}
async function go(n){
 playing=false;resource='';page=n;closeModal()
 if(n===4)historyRows=await api('history')
 if(n===5)await statsData()
 if(n===6)tests=await api('tests')
 if(n===0||n===2)S=await api('state')
 render();window.scrollTo(0,0)
}
function render(){
 charts.forEach(c=>c.destroy());charts=[]
 root.innerHTML=`<aside>${brand}<div class="label">Supervision</div>${pages.map((x,n)=>(n===4?'<div class="label">Analyse</div>':'')+btn(x,`go(${n})`,page===n?'selected':'',['home','tune','pulse','layers','history','chart','test'][n])).join('')}<div class="foot"><div class="row"><i class="dotbox">${icon('user')}</i><div>${role}<br><small>Session locale</small></div></div>${btn('Déconnexion',"api('logout',{}).then(login)",'','exit')}</div></aside>
 <main><header class="bar"><div class="row"><span class="muted">Gestion des incidents</span><span class="muted">/</span><b>${pages[page]}</b></div><div class="row">${pill('<i class="dot"></i> Simulation locale','good')}<span class="muted">ENSMR &nbsp; / &nbsp; ISIP</span></div></header><section class="page${page} view${plot}">${[home,config,simulation,listCases,historyPage,statistics,validation][page]()}</section></main>`
 if(page===5&&summary.E02)draw()
 if(page===1)configEvents()
}
function kpis(){
 const all=S.inc,closed=all.filter(i=>i.state===8),active=all.filter(i=>i.state<7),avg=closed.reduce((x,i)=>x+i.end-i.start,0)/closed.length
 return `<div class="grid kpi">${metric('Incidents détectés',all.length,'layers')+metric('En traitement',active.length,'pulse','warn')+metric('Résolus',closed.length,'check','good')+metric('Escaladés ouverts',all.filter(i=>i.state===7).length,'alert','bad')+metric('Délai moyen',closed.length?num(avg)+' s':'—','history')}</div>`
}
function graph(){
 let h=S.host,busy=Object.values(S.busy).flat()
 let nodes=[['Portail',16,11,'app'],['Notes',49,11,'app'],['Authentification',84,11,'lock'],['Base',32.5,37,'db'],['A',32.5,63,'server'],['B',84,63,'server'],['DA',32.5,89,'disk'],['DB',84,89,'disk']]
 let lines=[['M160 192V240H325V280'],['M490 192V240H325V280'],['M840 192V540'],['M325 712V800'],['M840 712V800'],['M325 452V534',h==='B'],['M452 370H760V534',h==='A',true]]
 let selected=resource?`<div class="panel blue">${titles[resource]} · ${resource==='Base'?'Hébergée sur '+h:resource==='A'||resource==='B'?'Dépend du disque '+resource:resource.startsWith('D')?S.disks[resource].slice(0,2).reverse().join(' / ')+' Go':resource==='Authentification'?'Dépend de B':'Dépend de la base'} </div>`:''
 return `<div class="card graphbox"><div class="bar"><h2>Infrastructure</h2>${pill(h==='B'?'Réplique active sur B':'Base principale sur A',h==='B'?'good':'off')}</div>
 <div class="graph"><svg viewBox="0 0 1000 1000" preserveAspectRatio="none"><defs><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="11" orient="auto"><path fill="#7088a7" d="M0 0L10 5 0 10z"/></marker></defs>${lines.map(([d,dotted,alt])=>`<path d="${d}" fill="none" stroke="${alt?'#387bfd':'#8da2bd'}" stroke-width="2.5" ${dotted?'stroke-dasharray="8 7"':''} marker-end="url(#tip)"/>`).join('')}</svg>
 ${nodes.map(([r,x,y,ic])=>{
 let ok=S.up[r]??S.services[r],d=S.disks[r],u=d?100*d[1]/d[0]:0,c=d?(u>=S.config.urgent?'bad':u>=S.config.alert?'warn':'good'):ok?'good':(S.maintenance&&r==='A'?'off':'bad')
 let sub=d?num(u)+' % · '+d[0]+' Go':ok?'Disponible':'Indisponible'
 if(r==='B'&&ok)sub=S.units+' unité(s) libre(s)'
 if(r==='A'&&S.maintenance)sub='Maintenance'
 if(busy.includes(r)){c='blue';sub='Intervention'}
 return `<button class="node ${c} ${resource===r?'focus':''}" style="left:${x}%;top:${y}%" onclick="resource=resource==='${r}'?'':'${r}';render()"><span class="nodehead">${icon(ic)}${titles[r]}</span><span class="sub">${sub}</span></button>`}).join('')}</div>
 <div class="legend">${['Normal','Alerte','Critique','Intervention','Inactif'].map((t,n)=>`<span class="${['good','warn','bad','blue','off'][n]}"><i class="dot"></i>${t}</span>`).join('')}<span>┄ Secours</span></div>${selected}</div>`
}
function timeline(log=S.log,n=6){
 return `<div class="card"><div class="bar"><h2>Journal des événements</h2>${pill(log.length+' entrées','off')}</div>${log.slice(-n).reverse().map(([t,id,k,m,v,a])=>`<div class="log"><time>${time(t)}</time><div><b>${esc(k)}</b> <small>${id?' · INC-'+String(id).padStart(2,'0'):''} · v${v} · ${esc(a)}</small><p>${esc(k==='Autorisation'?m.split(' · ').slice(0,2).join(' · '):m)}</p></div></div>`).join('')||'<p class="panel">Le journal se remplira au premier événement.</p>'}</div>`
}
function home(){
 return title('Tableau de bord',`${S.key}  ·  ${scenario().title}  ·  ${time(S.cursor)}  ·  Politique ${S.config.policy}`,btn('Scénarios','go(3)','','layers')+btn('Ouvrir la simulation','go(2)','primary','arrow'))+
 kpis()+`<div class="grid ledger">${graph()}${timeline(S.log.filter(x=>x[2]!=='Décision'),6)}</div><div class="grid mt"><div class="card"><h2>Stockage</h2>${Object.entries(S.disks).map(([r,[cap,v]])=>`<div class="line"><div class="bar"><b>${titles[r]}</b><span>${v} / ${cap} Go &nbsp; <b>${num(100*v/cap)} %</b></span></div><div class="progress ${100*v/cap>=S.config.alert?'warn':'good'}"><i style="width:${100*v/cap}%"></i></div></div>`).join('')}</div>
 <div class="card"><div class="bar"><h2>Services supervisés</h2>${pill(Object.values(S.services).filter(Boolean).length+' / 4 actifs','off')}</div><div class="grid mt">${Object.entries(S.services).map(([k,v])=>`<div class="bar"><span>${titles[k]}</span>${pill(v?'En ligne':'Arrêté',v?'good':'bad')}</div>`).join('')}</div>${S.maintenance?'<p class="panel warn">Maintenance ouverte · remettre A en service.</p>':''}</div></div>`
}
function config(){
 const c=S.config
 const field=(key,text,v,step=1)=>`<label>${text}<input name="${key}" type="number" step="${step}" value="${v}" min="0" required></label>`
 const select=(key,text,v,a,b)=>`<label>${text}<select name="${key}"><option value="1" ${v?'selected':''}>${a}</option><option value="0" ${v?'':'selected'}>${b}</option></select></label>`
 return title('Configuration','Les valeurs définissent le prochain lot de données fictives.',admin()?btn('Charger le lot',"$('#cfg').requestSubmit()",'primary','play'):'Lecture seule')+
 `<form id="cfg"><fieldset style="border:none;padding:0;margin:0" ${admin()?'':'disabled'}><div class="grid"><div class="card"><h2>Stockage et capacité</h2>${['DA','DB'].map(r=>`<h3 class="mt">${titles[r]} · Go</h3><div class="grid fields">${['Capacité','Occupé','Récupérable'].map((t,n)=>field(r+n,t,c[r][n],.1)).join('')}</div>`).join('')}<div class="grid fields mt">${field('reserve','Réserve (Go)',c.reserve)+field('units','Unités libres sur B',c.units)}</div></div>
 <div class="card"><h2>Serveurs et authentification</h2><div class="grid fields mt">${select('A','Serveur A',c.A,'Actif','Arrêté')+select('B','Serveur B',c.B,'Actif','Arrêté')+select('privileged','Compte U01',c.privileged,'Privilégié','Ordinaire')+select('session','Session',c.session,'Active','Inactive')+field('count','Nombre d’échecs',c.times.length)}</div>
 <p class="mt">Instants des échecs en secondes, séparés par des virgules</p><input style="width:100%" name="times" value="${c.times.join(', ')}"><small>Les valeurs négatives initialisent la fenêtre de 120 s à t = 0.</small></div>
 <div class="card"><h2>Paramètres du moteur</h2><div class="grid fields mt">${select('policy','Politique',c.policy==='A','A · Adaptative','F · Fixe')+field('seed','Graine',c.seed)+field('prob','Échec (%)',c.prob*100,.1)+field('alert','Alerte (%)',c.alert)+field('fast','Rapide (%)',c.fast)+field('urgent','Immédiate (%)',c.urgent)+select('manual','Intervention',c.manual,'Manuelle','Banc auto')+field('queue','File (s)',c.queue)}</div></div>
 <div class="card"><h2>Règles actives</h2><p>Une modification en cours de simulation invalide les accords concernés.</p>${Object.keys(names).slice(0,6).map(a=>`<div class="bar line"><label class="check"><input type="checkbox" name="${a}" ${c.disabled.includes(a)?'':'checked'}>${a} · ${names[a]}</label><small>${durations[a]} s</small></div>`).join('')}</div></div></fieldset></form>`
}
function configEvents(){
 const f=$('#cfg'),els=f.elements
 els.count.onchange=()=>{let n=+els.count.value;if(n<=500)els.times.value=Array.from({length:n},(_,i)=>Math.round(100*(i+1-n)/Math.max(1,n-1))).join(', ')}
 els.times.oninput=()=>els.count.value=els.times.value.trim()?els.times.value.split(',').length:0
 f.onsubmit=e=>{
 e.preventDefault()
 const d=Object.fromEntries(new FormData(f)),c={...defaults}
 for(let k in c)if(k in d)c[k]=typeof c[k]==='boolean'?d[k]==='1':+d[k]
 c.policy=d.policy==='1'?'A':'F';c.prob/=100
 for(let r of ['DA','DB'])c[r]=[0,1,2].map(n=>+d[r+n])
 c.disabled=Object.keys(names).slice(0,6).filter(a=>!d[a]);c.times=d.times.trim()?d.times.split(',').map(Number):[];if(c.times.some(t=>!Number.isInteger(t))||c.times.length!==+d.count)return toast('Vérifier le nombre et les instants des échecs.')
 loadCase('LIBRE',c)}
}


function listCases(){
 return title('Scénarios de référence','Les verdicts proviennent du rejeu automatique à 900 s. Ouvrez un lot pour suivre son déroulement.',pill(scenarios.filter(x=>x.ok).length+' / '+scenarios.length+' conformes','good'))+
 table(['Code','Scénario et conditions initiales','Attendu','Observé','Verdict',''],scenarios.map(x=>`<tr><td><b>${x.id}</b></td><td><b>${x.title}</b><br><small>${x.initial}</small></td><td>${x.expected}</td><td>${x.actual}</td><td>${pill(x.ok?'Conforme':'Écart',x.ok?'good':'bad')}</td><td>${admin()?btn('Ouvrir',`loadCase('${x.id}')`,'','play'):''}</td></tr>`).join(''))
}
async function loadCase(key,config){
 playing=false;focus=0;pane=0;resource=''
 S=await api('control',{op:'load',key,config});page=2;render();window.scrollTo(0,0)
}
async function act(op,args={}){
 if(pending)return
 pending=true
 try{
 if(op!=='tick')playing=false
 S=await api('control',{op,sid:S.sid,...args})
 if(S.next===null)playing=false
 if(page===2)render()
 } finally{pending=false}
}
function toggle(){if(S.next===null)return toast('Lot terminé. Réinitialiser pour le rejouer.');playing=!playing;render()}
setInterval(()=>{if(playing&&!pending&&page===2)act('tick',{delta:speed*.25})},250)
function setPane(n){pane=n;render()}
function pick(n){focus=n;render()}
function dossiers(){
 return table(['Incident','Ressource','Priorité','État','Action','Délai'],[...S.inc].sort((a,b)=>a.priority-b.priority||a.start-b.start||a.id-b.id).map(i=>
 `<tr class="pick ${focus===i.id?'chosen':''}" onclick="pick(${i.id})"><td><b>${caption(i)}</b></td><td>${label(i)}</td><td>${priority(i)}</td><td>${status(i)}</td><td>${i.action||'—'}</td><td>${num((i.end??S.cursor)-i.start)} s</td></tr>`).join(''),
 `<div class="bar"><h2>Dossiers par priorité</h2><small>Sélectionner une ligne</small></div>`)
}
function overview(){
 const {config:c}=S
 return `<div class="card"><div class="bar"><h2>État du lot</h2>${pill(S.key,'off')}</div>
 <div class="panel"><b>Observations initiales</b><p>${scenario().initial}</p></div>
 ${['DA','DB'].map(r=>`<div class="line"><div class="bar"><b>${titles[r]}</b><span>${S.disks[r][1]} / ${S.disks[r][0]} Go</span></div><div class="progress ${100*S.disks[r][1]/S.disks[r][0]>=c.alert?'warn':'good'}"><i style="width:${100*S.disks[r][1]/S.disks[r][0]}%"></i></div></div>`).join('')}
 <div class="bar line">Réserve de stockage<b>${S.reserve} Go</b></div>
 <div class="bar line">Capacité de secours<b>${S.units} unité(s)</b></div>
 <div class="bar line">Services accessibles<b>${Object.values(S.services).filter(Boolean).length} / 4</b></div>
 <div class="panel blue">Le moteur attend la prochaine observation.</div></div>`
}
function decision(i){
 if(!i)return overview()
 let buttons=''
 if(i.state===2&&admin())buttons=btn('Accepter',`act('answer',{id:${i.id},token:${i.token},yes:true})`,'primary','check')+btn('Refuser',`act('answer',{id:${i.id},token:${i.token},yes:false})`)
 if(i.state===4&&admin())buttons=btn('Simuler un échec',`act('fail',{id:${i.id}})`,'','alert')
 if(i.state===7&&!i.human&&i.kind!=='X'&&!admin())buttons=btn('Proposer une correction',`act('repair',{id:${i.id}})`,'primary')
 let acct=S.accounts[i.res]
 return `<div class="card"><div class="bar"><h2>${caption(i)} · ${label(i)}</h2>${status(i)}</div>
 <div class="bar line"><span>Impact <b>${['fort','moyen','faible'][i.impact]}</b></span><span>Urgence <b>${['immédiate','rapide','planifiable'][i.urgency]}</b></span>${priority(i)}</div>
 ${i.state===0?`<div class="panel"><b>Observation · t = ${i.start} s</b><p>${i.kind==='C'?i.count+' échecs distincts sur 120 s':i.kind==='D'?S.disks[i.res][1]+' Go occupés sur '+S.disks[i.res][0]+' Go · seuil de '+S.config.alert+' %':i.kind==='S'?'Arrêt du serveur observé':'Événement inconnu'}</p></div>`:''}
 ${i.affected.length?`<div class="panel warn"><b>Cause confirmée · ${label(i)}</b><br>Symptômes rattachés · ${i.affected.map(x=>titles[x]).join(', ')}</div>`:''}
 ${i.calc.length?`<div class="panel calc">${i.calc.map(esc).join('<br>')}</div>`:''}
 ${Object.entries(i.reasons).map(([a,m])=>`<div class="bar line"><b>${a} · ${names[a]}</b>${pill(m,m==='Retenue'?'good':'off')}</div>`).join('')}
 ${i.action?`<div class="panel blue"><b>${i.action} · ${names[i.action]}</b> &nbsp; / &nbsp; ${durations[i.action]} s · règle v${S.version}${i.state===2?`<br>Accord requis avant t = ${i.since+300} s`:''}</div>`:''}
 ${i.reason?`<div class="panel bad">Escalade · ${esc(i.reason)}</div>`:''}
 ${i.attempts.filter(a=>a.end!==null).map(a=>`<div class="panel ${a.ok?'good':'bad'}"><b>${a.action} · ${a.ok?'Preuve validée':'Échec du contrôle'}</b><br>${esc(a.proof)}</div>`).join('')}
 ${acct?`<p>Compte ${acct.until?'bloqué jusqu’à '+time(acct.until):'non bloqué'} · ${+acct.session} session active</p>`:''}
 ${buttons?`<div class="tools mt">${buttons}</div>`:''}</div>`
}
function reservations(){
 return `<div class="card"><div class="bar"><h2>Exécution et réservations</h2>${pill(Object.keys(S.busy).length+' / 2 places')}</div>
 ${S.inc.filter(i=>[4,3,2].includes(i.state)).map(i=>`<div class="line"><div class="bar"><b>${i.action} · ${names[i.action]}</b>${status(i)}</div><p>${S.busy[i.id]?.join(' · ')||(i.state===2?'Accord de l’administrateur requis':`Aucune réservation partielle · attente ${num(S.cursor-i.since)} s`)}</p>${i.state===4?`<div class="progress"><i style="width:${Math.min(100,100*(S.cursor-i.since)/durations[i.action])}%"></i></div>`:''}</div>`).join('')||'<p class="panel">Toutes les ressources sont libres.</p>'}
 ${S.maintenance?'<div class="panel warn">Maintenance de A en attente · la base utilise B.</div>':''}</div>`
}
function simulation(){
 const i=S.inc.find(i=>i.id===focus)||S.inc.find(i=>i.state===2)||S.inc[0]
 if(i)focus=i.id
 const controls=admin()?btn(playing?'Pause':S.cursor||S.log.length?'Reprendre':'Démarrer','toggle()','primary',playing?'pause':'play')+
 btn('Événement',"act('step')",'','next')+btn('Terminer',"act('end')")+btn('Réinitialiser',"focus=0;act('reset')",'','reset')+`<select aria-label="Vitesse" onchange="speed=+this.value">${[1,5,10,50].map(v=>`<option value="${v}" ${v===speed?'selected':''}>×${v}</option>`).join('')}</select>`:''
 const rules=`<div class="card"><h2>Règles · version ${S.version}</h2>${Object.keys(names).slice(0,6).map(a=>`<div class="bar line"><b>${a} · ${names[a]}</b>${admin()?btn(S.config.disabled.includes(a)?'Activer':'Désactiver',`act('rule',{action:'${a}',enabled:${S.config.disabled.includes(a)}})`):pill(S.config.disabled.includes(a)?'Inactive':'Active')}</div>`).join('')}</div>`
 return title(`${S.key} · ${scenario().title}`,scenario().initial,btn('Changer de lot','go(3)','','layers'))+
 `<div class="bar card" style="padding:13px 20px"><div class="row"><span class="clock">${time(S.cursor)}</span>${pill('t = '+num(S.cursor)+' s','off')}${pill(S.config.policy==='A'?'A · Adaptative':'F · Fixe')}${pill(S.config.manual?'Manuel':'Banc auto','off')}</div><div class="tools">${controls}${btn('Actualiser','go(2)')}</div></div>
 <div class="bar" style="margin:18px 0">${tabbar(['Décisions','Infrastructure','Ressources','Chronologie','Bilan','Règles'],pane,'setPane')}${pill(S.next===null?'Terminé':playing?'En cours':'En pause',playing?'good':'off')}</div>`+
 [()=>`<div class="grid ledger"><div>${dossiers()}${reservations()}</div>${decision(i)}</div>`,
 ()=>`<div class="grid ledger">${graph()}${decision(i)}</div>`,
 ()=>`<div class="grid ledger"><div>${reservations()}${dossiers()}</div>${timeline(S.log.filter(x=>['Attente','Réservation','Libération','Preuve'].includes(x[2])),6)}</div>`,
 ()=>`<div class="grid">${timeline(S.log,5000)}<div>${dossiers()}${decision(i)}</div></div>`,
 ()=>kpis()+`<div class="grid ledger"><div>${dossiers()}${reservations()}</div>${timeline(S.log.filter(x=>['Preuve','Maintenance','Autorisation'].includes(x[2])),6)}</div>`,
 ()=>`<div class="grid">${rules}${timeline(S.log.filter(x=>['Règle','Caduc','Décision'].includes(x[2])),8)}</div>`][pane]()
}
let filtered=[]
function historyPage(){
 return title('Historique','Lots interactifs enregistrés dans SQLite · dates en UTC',btn('Exporter CSV','exportHistory()','primary','download'))+
 `<div class="tools card"><input id="search" style="flex:1" placeholder="Rechercher un scénario, un compte, une action…" oninput="filterRows()">${[['Toutes priorités','P1','P2','P3'],['Politiques','A','F'],['Tous les états',...states]].map((a,i)=>`<select id="f${i}" onchange="filterRows()">${a.map((t,j)=>`<option value="${j?t:''}">${t}</option>`).join('')}</select>`).join('')}</div><div id="rows" class="mt">${historyTable(historyRows)}</div>`
}
function filterRows(){
 let q=$('#search').value.toLowerCase()
 $('#rows').innerHTML=historyTable(historyRows.filter(r=>[r.scenario,label(r.i),caption(r.i),r.id,r.i.action,r.i.proof,r.i.reason].join(' ').toLowerCase().includes(q)&&['P'+r.i.priority,r.policy,states[r.i.state]].every((v,n)=>!$('#f'+n).value||v===$('#f'+n).value)))
}
function historyTable(list){
 filtered=list
 return table(['Lot','Date UTC','Scénario','Incident','Priorité','Politique','Action','Essais','État','Durée',''],list.map(({i,id,date,scenario,policy})=>`<tr><td>#${id}</td><td>${date}</td><td>${scenario}</td><td>${caption(i)} · ${label(i)}</td><td>${priority(i)}</td><td>${policy}</td><td>${i.action||'—'}</td><td>${i.attempts.length}</td><td>${status(i)}</td><td>${i.end==null?'—':i.end-i.start+' s'}</td><td>${btn('Détails',`detail(${id},${i.id})`)}</td></tr>`).join(''))
}
function closeModal(){$('.modal')?.remove()}
async function detail(id,n){
 let st=await api('history/'+id)
 root.insertAdjacentHTML('beforeend',`<div class="modal"><div class="card"><div class="bar"><h2>Lot #${id} · INC-${n} · t = ${st.now} s</h2>${btn('Fermer','closeModal()')}</div>${timeline(st.log.filter(x=>!x[1]||x[1]===n),5000)}</div></div>`)
}
async function exportHistory(){
 let rows=[['Lot','Date UTC','Scénario','Politique','Incident','Type','Ressource','Priorité','État','Action','Essais','Durée','Preuve','Journal']]
 let logs={}
 for(let r of filtered){
 const i=r.i
 logs[r.id]??=await api('history/'+r.id)
 rows.push([r.id,r.date,r.scenario,r.policy,i.id,i.kind,i.res,'P'+i.priority,states[i.state],i.action,i.attempts.length,i.end==null?'':i.end-i.start,i.proof,JSON.stringify(logs[r.id].log.filter(x=>x[1]===i.id))])}
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+rows.map(r=>r.map(t=>'"'+String(t).replaceAll('"','""')+'"').join(';')).join('\r\n')],{type:'text/csv'}));a.download='historique.csv';a.click();URL.revokeObjectURL(a.href)
}
function validation(){
 return title('Tests et validation','Contrôles exécutés par Pytest · référentiel EF01 à EF23',pill(tests.filter(t=>t.statut==='Réussi').length+' / '+tests.length+' réussis','good'))+
 table(['Test','Exigences','Résultat attendu','Résultat obtenu','Statut'],tests.map(t=>`<tr><td><b>${t.test}</b></td><td>${t.exigences}</td><td>${esc(t.attendu)}</td><td>${esc(t.obtenu)} ${esc(t.ecart)}</td><td>${pill(t.statut,t.statut==='Réussi'?'good':'bad')}</td></tr>`).join(''))+
 '<div class="panel warn">Validation métier en attente · les scénarios SC05, SC06 et SC11 restent à soumettre à l’encadrement.</div>'
}


const plots=[['plafond','Délai plafonné à 900 s','s'],['delai','Délai des dossiers résolus','s'],['automatique','Résolution automatique','%'],['escalade','Passage en escalade','%'],['ouverts','Dossiers ouverts à 900 s','%'],['tentatives','Tentatives automatiques','par incident'],['file','Attente en file','s'],['accord','Attente d’accord','s'],['D','Composition du lot','incidents']]
let selectMetric=0,cell='E02',refresh
async function statsData(){
 let data=await api('results/'+mode)
 summary=data.summary;job=data.job;clearTimeout(refresh)
 if(job.running)refresh=setTimeout(async()=>{if(page===5){await statsData();render()}},2000)
}
async function changeMode(v){mode=v;await statsData();render()}
async function campaign(){await api('campaign',{mode});await statsData();render()}
function setPlot(n){plot=n;render()}
const canvas=(t,id)=>`<div class="card"><h2>${t}</h2><div class="chart"><canvas id="${id}"></canvas></div></div>`
function statistics(){
 let a=summary[cell],keys=Object.keys(summary).slice(0,9)
 let head=title('Comparaison des politiques','F · Réponse fixe &nbsp; / &nbsp; A · Réponse adaptative',`<select onchange="changeMode(this.value)"><option value="complet">Campagne complète</option><option value="rapide" ${mode==='rapide'?'selected':''}>Pilote rapide</option></select>`+(admin()?btn(job.running?'En cours…':'Relancer','campaign()','','play'):'')+(a?`<a class="btn" href="/api/export/${mode}">${icon('download')} CSV</a>`:''))
 if(job.message)head+=`<div class="panel blue">${esc(job.message)}</div>`
 if(!a)return head+'<div class="panel">Lancer la campagne pour afficher les mesures.</div>'
 const metricKey=plots[selectMetric]
 let point=(key,t,unit,c,ic)=>metric(t,num(a.A[key])+unit,ic,c,'F · '+num(a.F[key])+unit)
 head+=`<div class="bar" style="margin:18px 0"><div class="row"><select id="cell" onchange="cell=this.value;render()">${keys.map(k=>`<option ${k===cell?'selected':''}>${k}</option>`).join('')}</select><b>${a.A.concurrence} % de lots concurrents · ${a.A.echec} % d’échec</b></div>${pill(num(a.A.lots*2,0)+' épisodes · '+a.diffs.length+' paires','off')}</div>
 <div class="grid kpi">${point('plafond','A · Délai plafonné',' s','blue','history')+point('automatique','A · Automatique',' %','good','check')+point('escalade','A · Escalade',' %','warn','alert')+point('ouverts','A · Ouverts',' %','bad','layers')+metric('Écart A − F',num(a.delta)+' s','chart','blue',`IC 95 % [${num(a.lo)} / ${num(a.hi)}]`)}</div>
 <div class="bar" style="margin-bottom:16px">${tabbar(['Comparaison','Indicateurs','Sensibilité','Analyse appariée'],plot,'setPlot')}${plot===1?`<select id="metric" onchange="selectMetric=+this.value;render()">${plots.map((m,n)=>`<option value="${n}" ${n===selectMetric?'selected':''}>${m[1]}</option>`).join('')}</select>`:pill('Horizon · 900 s','off')}</div>`
 const grid=(l,r)=>`<div class="grid">${l+r}</div>`
 if(plot===0)return head+grid(canvas('Délai plafonné par configuration (s)','main'),canvas('Résolution automatique (%)','second'))+`<div class="card"><h2>Lecture de ${cell}</h2><p>Le délai plafonné inclut les dossiers ouverts à 900 s. L’écart moyen A − F est de ${num(a.delta)} s. Le taux de dossiers ouverts varie de ${num(a.A.ouverts-a.F.ouverts)} points sous A.</p><p>La politique ${a.A.humaines<a.F.humaines?'adaptative':'fixe'} mobilise le moins de corrections humaines. On compte ${a.A.humaines} interventions sous A et ${a.F.humaines} sous F.</p></div>`
 if(plot===1)return head+grid(canvas(metricKey[1]+' · '+metricKey[2],'main'),canvas(selectMetric===8?'Répartition par type · '+cell:'Influence des échecs · concurrence à '+a.A.concurrence+' %','second'))+`<div class="card"><div class="bar"><h2>${cell} · ${metricKey[1]}</h2>${pill('Moyenne par réplication','off')}</div><div class="grid mt">${['F','A'].map(p=>`<div><b>${p==='F'?'Fixe':'Adaptative'}</b> &nbsp; ${num(a[p][metricKey[0]])} ${metricKey[2]}</div>`).join('')}</div></div>`
 if(plot===2)return head+grid(canvas('Sensibilité autour de E02 · attente en file (s)','main'),canvas('Sensibilité autour de E02 · dossiers ouverts (%)','second'))+
 table(['Variante','Délai A − F (s)','Escalade F','Escalade A','Ouverts F','Ouverts A'],['E02','R94','R96','Q240','Q360'].map((k,n)=>`<tr><td>${['Référence','Rapide à 94 %','Rapide à 96 %','File de 240 s','File de 360 s'][n]}</td><td>${num(summary[k].delta)}</td>${['escalade','ouverts'].map(x=>['F','A'].map(p=>`<td>${num(summary[k][p][x])} %</td>`).join('')).join('')}</tr>`).join(''))
 return head+grid(canvas('Écarts par paire · '+cell+' (s)','main'),`<div class="card"><h2>Différences appariées · ${cell}</h2>${[['Moyenne A − F',num(a.delta)+' s'],['Student · IC à 95 %',`[${num(a.lo)}  /  ${num(a.hi)}] s`],['Bootstrap · 5 000 tirages',a.bootstrap.map(x=>num(x)).join(' à ')+' s'],['Asymétrie',num(a.asymetrie)],['Résolus en commun',num(a.F.communs)],['Délai commun F / A',num(a.F.delai_commun)+' / '+num(a.A.delai_commun)+' s']].map(([k,v])=>`<div class="bar line">${k}<b>${v}</b></div>`).join('')}</div>`)+`<div class="panel warn">${a.lo>0?'Le délai plafonné favorise F.':a.hi<0?'Le délai plafonné favorise A.':'Le signe du gain reste incertain.'} ${a.A.ouverts>a.F.ouverts?'La part de dossiers ouverts augmente sous A. Le critère conjoint en faveur de A n’est pas satisfait.':''}</div>`
}
function draw(){
 const keys=Object.keys(summary).slice(0,9), colors=['#3566cf','#009885']
 const ds=(l,v,n)=>({label:l,data:v,backgroundColor:colors[n],borderColor:colors[n],borderRadius:4,maxBarThickness:48,tension:.15,pointRadius:5})
 function chart(id,type,labels,datasets,zero=true){
 charts.push(new Chart($('#'+id),{type,data:{labels,datasets},options:{animation:false,maintainAspectRatio:false,responsive:true,plugins:{legend:{position:'bottom',labels:{usePointStyle:true,boxWidth:9,padding:20,font:{size:14}}}},scales:type==='doughnut'?{}:{y:{beginAtZero:zero,grid:{color:'#e5ecf4'}},x:{grid:{display:false},ticks:{maxRotation:0}}}}}))
 }
 const data=(rows,k)=>['F','A'].map((p,n)=>ds(n?'Adaptative A':'Fixe F',rows.map(x=>summary[x][p][k]),n))
 if(plot===3){const d=summary[cell].diffs;chart('main','bar',d.map((x,n)=>n+1),[{...ds('A − F',d,1),backgroundColor:d.map(x=>colors[+(x<0)])}]);return}
 if(plot===2){
 let rows=['E02','R94','R96','Q240','Q360']
 for (let [id,k] of [['main','file'],['second','ouverts']])chart(id,'bar',['E02','94 %','96 %','240 s','360 s'],data(rows,k));return
 }
 let k=plot===0?'plafond':plots[selectMetric][0]
 chart('main','bar',keys,data(keys,k))
 if(plot===0)chart('second','bar',keys,data(keys,'automatique'))
 else if(selectMetric===8)chart('second','doughnut',['Disque','Serveur','Compte'],[{data:['D','S','C'].map(k=>summary[cell].F[k]),backgroundColor:[...colors,'#e49831']}])
 else chart('second','line',['10 %','20 %','30 %'],data(keys.filter(x=>summary[x].A.concurrence===summary[cell].A.concurrence),k),false)
}
init().catch(e=>{if(!$('#login'))toast(e.message)})
