(function(){
var d=document,$=function(s,c){return(c||d).querySelector(s)},$$=function(s,c){return[].slice.call((c||d).querySelectorAll(s))};
d.documentElement.classList.add('js');
var still=matchMedia('(prefers-reduced-motion: reduce)').matches;
function ses(k,v){try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){return null}}
/* menu */
var b=$('.burger'),nav=$('#nav');
b.addEventListener('click',function(){var o=nav.classList.toggle('open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Cerrar el menú':'Abrir el menú')});
/* pricing: duration pills */
function pick(g,i){$$('.pill',g).forEach(function(p){var on=p.dataset.i==i;p.classList.toggle('on',on);p.setAttribute('aria-pressed',on)});$$('.card',g).forEach(function(c){c.classList.toggle('show',c.dataset.i==i)})}
$$('.group').forEach(function(g){pick(g,g.dataset.sel);$$('.pill',g).forEach(function(p){p.addEventListener('click',function(){pick(g,p.dataset.i);$('.pills',g).classList.add('used')})})});
/* pricing: Premium / Diamond */
var tog=$('.toggle');
function tier(k,cb){var cur=$('.flip .group:not([hidden])'),nx=$('.flip .group[data-plan="'+k+'"]');tog.classList.add('used');tog.classList.toggle('dia',k==='diamond');
$$('.tg',tog).forEach(function(t){var on=t.dataset.plan===k;t.classList.toggle('on',on);t.setAttribute('aria-pressed',on)});
if(cur===nx){if(cb)cb();return}
function sw(){cur.hidden=true;cur.classList.remove('out');nx.hidden=false;if(!still){nx.classList.remove('in');void nx.offsetWidth;nx.classList.add('in')}if(cb)cb()}
if(still)sw();else{cur.classList.add('out');setTimeout(sw,270)}}
if(tog)$$('.tg',tog).forEach(function(t){t.addEventListener('click',function(){tier(t.dataset.plan)})});
/* plan finder */
var q=$('#quiz');
if(q){var P=JSON.parse(q.dataset.plans),k,sel;
var go=function(n){$$('.qz-step',q).forEach(function(s){s.hidden=s.dataset.s!=n});$$('.qz-n i',q).forEach(function(x,i){x.classList.toggle('on',i<n)})};
$$('.qz-step[data-s="1"] button',q).forEach(function(x){x.addEventListener('click',function(){k=x.dataset.k;go(2);$('.qz-step[data-s="2"] button',q).focus({preventScroll:true})})});
$$('.qz-step[data-s="2"] button',q).forEach(function(x){x.addEventListener('click',function(){var w=+x.dataset.k,o=P[k].o,i=0;o.forEach(function(v,j){if(v[0]<=w)i=j});if(w<o[0][0])i=0;sel=i;
$('.qz-t',q).textContent=P[k].n+', '+(o[i][0]===1?'1 mes':o[i][0]+' meses');
$('.qz-p',q).textContent=o[i][1]+' en un solo pago'+(o[i][0]>1?' ('+o[i][2]+' al mes)':'')+'.'+(k==='diamond'&&w<3?' En 4K el periodo mínimo es de 3 meses.':'')+(k==='premium'?' Va bien en teles HD y Full HD; si luego compras una 4K, tienes Diamond.':'');go(3)})});
$('.qz-r',q).addEventListener('click',function(){go(1)});
$('.qz-res .btn',q).addEventListener('click',function(e){e.preventDefault();$('#precios').scrollIntoView({behavior:still?'auto':'smooth'});tier(k,function(){var g=$('.flip .group[data-plan="'+k+'"]');pick(g,sel);var c=$('.card[data-i="'+sel+'"]',g);c.classList.remove('hit');void c.offsetWidth;c.classList.add('hit')})})}
/* WhatsApp chooser */
var pop=$('#pop'),last;
function open(a){last=d.activeElement;pop.hidden=false;ses('wa','1');var f=$(a?'.pop-x':'.wo',pop);f.focus({preventScroll:true})}
function shut(){pop.hidden=true;if(last&&last.focus)last.focus({preventScroll:true})}
$$('.js-wa').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();open()})});
pop.addEventListener('click',function(e){if(e.target===pop||e.target.closest('.pop-x'))shut();else if(e.target.closest('.wo'))setTimeout(shut,60)});
d.addEventListener('keydown',function(e){if(pop.hidden)return;if(e.key==='Escape')shut();if(e.key==='Tab'){var f=$$('a,button',pop),i=f.indexOf(d.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}}});
if(location.pathname==='/'){var au=function(){var h=d.documentElement.scrollHeight-innerHeight;if(ses('wa'))return removeEventListener('scroll',au);if(h>400&&scrollY/h>=.7){removeEventListener('scroll',au);open(true)}};addEventListener('scroll',au,{passive:true})}
/* mobile bar */
var bar=$('#bar'),hero=$('#hero'),past=false,bl=[];
function up(){var on=past&&!bl.length;bar.classList.toggle('on',on);bar.setAttribute('aria-hidden',!on);$$('a',bar).forEach(function(a){a.tabIndex=on?0:-1})}
if('IntersectionObserver'in window){if(hero)new IntersectionObserver(function(e){past=!e[0].isIntersecting&&e[0].boundingClientRect.top<0;up()}).observe(hero);
var io=new IntersectionObserver(function(es){es.forEach(function(e){bl=bl.filter(function(x){return x!==e.target});if(e.isIntersecting)bl.push(e.target)});up()});$$('.pricing,.trial,.quiz,#footer').forEach(function(x){io.observe(x)});
/* table of contents */
var ls=$$('.toc a');if(ls.length){var t=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)ls.forEach(function(l){l.classList.toggle('on',l.hash==='#'+e.target.id)})})},{rootMargin:'-15% 0px -70%'});$$('.prose h2[id],#faq').forEach(function(h){t.observe(h)})}}
})();
