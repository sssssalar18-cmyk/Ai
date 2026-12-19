const form=document.getElementById('chatForm');
const promptBox=document.getElementById('prompt');
const messages=document.getElementById('messages');
const welcome=document.getElementById('welcome');
const send=document.getElementById('send');
function addMessage(text,kind){const el=document.createElement('div');el.className='message '+kind;el.textContent=text;messages.appendChild(el);el.scrollIntoView({behavior:'smooth',block:'end'});return el}
function resize(){promptBox.style.height='auto';promptBox.style.height=Math.min(promptBox.scrollHeight,180)+'px'}
promptBox.addEventListener('input',resize);
document.querySelectorAll('.suggestion').forEach(b=>b.addEventListener('click',()=>{promptBox.value=b.textContent;resize();promptBox.focus()}));
document.getElementById('newChat').addEventListener('click',()=>{messages.innerHTML='';welcome.hidden=false;promptBox.value='';resize()});
form.addEventListener('submit',async e=>{e.preventDefault();const message=promptBox.value.trim();if(!message||send.disabled)return;welcome.hidden=true;addMessage(message,'user');promptBox.value='';resize();send.disabled=true;const loading=document.createElement('div');loading.className='typing';loading.innerHTML='شورا در حال بررسی درخواست است <span class="dots"><i></i><i></i><i></i></span>';messages.appendChild(loading);loading.scrollIntoView({behavior:'smooth',block:'end'});
try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})});const data=await res.json();loading.remove();if(!res.ok)throw new Error(data.detail||'درخواست ناموفق بود.');addMessage(data.answer,'assistant')}
catch(err){loading.remove();addMessage('خطا: '+err.message,'error')}
finally{send.disabled=false;promptBox.focus()}});
