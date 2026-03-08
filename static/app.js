let token = localStorage.getItem('token')||null;
let role = localStorage.getItem('role')||null;
let username = localStorage.getItem('username')||null;
let dt = null;

function decodeJwtPayload(t){
  try{
    const parts = t.split('.'); if(parts.length<2) return null;
    const payload = parts[1];
    // base64url decode
    const b64 = payload.replace(/-/g,'+').replace(/_/g,'/');
    const json = decodeURIComponent(atob(b64).split('').map(function(c){ return '%'+('00'+c.charCodeAt(0).toString(16)).slice(-2); }).join(''));
    return JSON.parse(json);
  }catch(e){ return null }
}

function ensureUsernameFromToken(){
  if(!username && token){
    const p = decodeJwtPayload(token);
    if(p && p.username) { username = p.username; localStorage.setItem('username', username); }
  }
}

function setAuth(t, r, u){
  token = t; role = r; username = u||null;
  if(t){ localStorage.setItem('token', t); localStorage.setItem('role', r); if(u) localStorage.setItem('username', u); }
  else { localStorage.removeItem('token'); localStorage.removeItem('role'); localStorage.removeItem('username'); }
  updateUI();
}

function updateUI(){
  if(role==='admin'){
    document.getElementById('btnAdd').classList.remove('d-none');
    document.getElementById('btnUsers').classList.remove('d-none');
  } else {
    document.getElementById('btnAdd').classList.add('d-none');
    document.getElementById('btnUsers').classList.add('d-none');
  }
  // show change-password for any logged-in user
  if(token) document.getElementById('btnChangePw').classList.remove('d-none'); else document.getElementById('btnChangePw').classList.add('d-none');
  if(token){ document.getElementById('btnLogin').classList.add('d-none'); document.getElementById('btnLogout').classList.remove('d-none'); }
  else { document.getElementById('btnLogin').classList.remove('d-none'); document.getElementById('btnLogout').classList.add('d-none'); }
}

function openModal(id){
  const el = document.getElementById(id);
  if(!el) return;
  let inst = bootstrap.Modal.getInstance(el);
  if(!inst) inst = new bootstrap.Modal(el);
  inst.show();
  // Use Bootstrap event to focus inside after the modal is fully shown
  el.addEventListener('shown.bs.modal', function handler(){
    try{
      if(el.getAttribute('aria-hidden')==='true') el.setAttribute('aria-hidden','false');
      if(el.getAttribute('aria-hidden')==='false') el.removeAttribute('aria-hidden');
      const focusable = el.querySelector('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if(focusable) focusable.focus();
    }catch(e){}
  }, {once:true});
  // Before the modal hides, ensure no focused descendant remains inside the modal
  el.addEventListener('hide.bs.modal', function hideHandler(){
    try{
      const active = document.activeElement;
      if(active && el.contains(active)){
        try{ active.blur(); }catch(e){}
      }
      const after = document.getElementById('btnAdd') || document.getElementById('btnLogin') || document.body;
      if(after) try{ after.focus(); }catch(e){}
    }catch(e){}
  }, {once:true});
}

function closeModal(id){
  let el = null;
  if(id) el = document.getElementById(id);
  if(!el) el = document.querySelector('.modal.show');
  if(!el) return;
  let inst = bootstrap.Modal.getInstance(el);
  if(!inst) inst = new bootstrap.Modal(el);
  // Move focus to a visible control BEFORE hiding so a focused descendant isn't hidden
  try{
    const after = document.getElementById('btnAdd') || document.getElementById('btnLogin') || document.body;
    // If a descendant of the modal is focused, blur it before hiding to avoid aria-hidden conflicts
    try{
      const active = document.activeElement;
      if(active && el.contains(active)){
        try{ active.blur(); }catch(e){}
      }
    }catch(e){}
    if(after) after.focus();
  }catch(e){}
  // delay hide slightly to ensure blur and focus change take effect in browser
  setTimeout(()=>{ inst.hide(); }, 100);
}

function openAdd(){
  document.getElementById('modalTitle').innerText='Add Student';
  const form = document.getElementById('studentForm');
  if(form) form.reset();
  // make StudentID editable when adding
  const sid = document.querySelector('#studentForm [name="StudentID"]'); if(sid) sid.readOnly = false;
  openModal('studentModal');
}

async function doLogin(){
  const form = document.getElementById('loginForm');
  const fd = new FormData(form); const obj = {};
  fd.forEach((v,k)=>obj[k]=v);
  const res = await fetch('/api/login',{method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(obj)});
  const j = await res.json();
  if(!res.ok){ alert(j.error||'Login failed'); return }
  setAuth(j.token, j.role, j.username);
  closeModal('loginModal');
  loadTable();
}

function logout(){ setAuth(null,null); loadTable(); }

async function loadTable(){
  if(dt) dt.destroy();
  dt = $('#studentTable').DataTable({
    ajax: { url: '/api/students', dataSrc: '',
      beforeSend: function(jqXHR){ if(token) jqXHR.setRequestHeader('Authorization','Bearer '+token); },
      error: function(xhr){ if(xhr.status===401){ alert('Please login first'); window.location='/'; } }
    },
    columns: [
      {data:'StudentID'}, {data:'Name'}, {data:'Dep'}, {data:'Course'}, {data:'Year'}, {data:'Roll'},
      {data:'Phone', render: function(data,type,row){ if(role==='admin') return data||''; return data? 'Hidden' : ''; } },
      {data:'Email', render: function(data,type,row){ if(role==='admin') return data||''; return data? 'Hidden' : ''; } },
      {data:null, orderable:false, render: function(data,type,row){
        if(role!=='admin') return '<span class="text-muted">No actions</span>';
        let buttons = '<button class="btn btn-sm btn-info" onclick="editRow(\''+row.StudentID+'\')">Edit</button> ';
        buttons += '<button class="btn btn-sm btn-danger" onclick="deleteRow(\''+row.StudentID+'\')">Delete</button>';
        return buttons;
      }}
    ],
    // hide Actions column entirely for non-admins
    columnDefs: [
      { targets: -1, visible: role==='admin' }
    ],
    // no DataTables export buttons here; use the top-level Export CSV/PDF buttons instead
  });
}

function showLogin(){ openModal('loginModal'); }
function closeLogin(){ closeModal('loginModal'); }

async function submitStudent(){
  const form = document.getElementById('studentForm');
  // Bootstrap validation
  if(!form.checkValidity()){
    form.classList.add('was-validated');
    return;
  }
  const fd = new FormData(form); const obj = {};
  fd.forEach((v,k)=>obj[k]=v);
  // additional checks
  if(!/[^@]+@[^@]+\.[^@]+/.test(obj.Email)){
    alert('Invalid email'); return
  }
  if(obj.Phone && !/^\+?\d{7,15}$/.test(obj.Phone)){
    alert('Invalid phone'); return
  }
  if(!token || role!=='admin'){ alert('You must be logged in as admin to add students'); showLogin(); return }
  const headers = {'Content-Type':'application/json','Authorization':'Bearer '+token};
  const res = await fetch('/api/students',{method:'POST', headers, body: JSON.stringify(obj)});
  let j = {};
  try{ j = await res.json(); }catch(e){ j.error = 'Server returned unexpected response'; }
  if(res.status===401){ alert('Session expired or not authorized — please login'); setAuth(null,null); showLogin(); return }
  if(!res.ok){ alert(j.error||'Add failed'); return }
  closeModal('studentModal');
  loadTable();
}

async function editRow(id){
  // require login first
  if(!token){ alert('Please login first'); showLogin(); return }
  // fetch students list and populate form
  const headers = {};
  if(token) headers['Authorization']='Bearer '+token;
  const res = await fetch('/api/students', {headers});
  if(res.status===401){ alert('Please login first'); setAuth(null,null); showLogin(); return }
  if(!res.ok){ const err = await res.json().catch(()=>({error:'load failed'})); alert(err.error||'Cannot load students'); return }
  const data = await res.json();
  const s = Array.isArray(data) ? data.find(x=>x.StudentID===id) : null;
  if(!s){ alert('Not found'); return }
  const form = document.getElementById('studentForm');
  for(const k in s) if(form.elements[k]) form.elements[k].value = s[k];
  // make StudentID readonly during edit to prevent changing primary identifier
  const sid = form.elements['StudentID']; if(sid) sid.readOnly = true;
  document.getElementById('modalTitle').innerText='Edit Student';
  openModal('studentModal');
  // change submit handler to PUT
  const saveBtn = document.querySelector('#studentModal .modal-footer .btn-primary');
  saveBtn.onclick = async function(){
    const fd = new FormData(form); const obj = {}; fd.forEach((v,k)=>obj[k]=v);
    if(!obj.Email || !/[^@]+@[^@]+\.[^@]+/.test(obj.Email)){ alert('Invalid email'); return }
    const headers={'Content-Type':'application/json'}; if(token) headers['Authorization']='Bearer '+token;
    const r = await fetch('/api/students/'+encodeURIComponent(id), {method:'PUT', headers, body: JSON.stringify(obj)});
    if(!r.ok){ alert((await r.json()).error||'Update failed'); return }
    closeModal('studentModal'); loadTable();
    // restore submit handler and make StudentID editable again for future adds
    saveBtn.onclick = submitStudent; // restore
    const sid2 = document.querySelector('#studentForm [name="StudentID"]'); if(sid2) sid2.readOnly = false;
  }
}

async function deleteRow(id){
  if(!confirm('Delete '+id+'?')) return;
  const headers = {};
  if(token) headers['Authorization']='Bearer '+token;
  const res = await fetch('/api/students/'+encodeURIComponent(id), {method:'DELETE', headers});
  if(!res.ok){ alert((await res.json()).error||'Delete failed'); return }
  loadTable();
}

// user management
async function openUsers(){ openModal('userModal'); loadUsers(); }
async function closeUsers(){ closeModal('userModal'); }
async function loadUsers(){
  const headers = {};
  if(token) headers['Authorization']='Bearer '+token;
  const res = await fetch('/api/users', {headers});
  if(res.status===401){ alert('Please login as admin'); setAuth(null,null); showLogin(); return }
  if(!res.ok){ alert('Cannot load users'); return }
  const data = await res.json(); const tbody = document.querySelector('#usersTable tbody'); tbody.innerHTML='';
  data.forEach(u=>{
    const tr=document.createElement('tr');
    const actions = [];
    actions.push(`<button class="btn btn-sm btn-danger" onclick="delUser('${u.username}')">Delete</button>`);
    actions.push(`<button class="btn btn-sm btn-warning ms-1" onclick="openChangePw('${u.username}')">Reset PW</button>`);
    tr.innerHTML=`<td>${u.username}</td><td>${u.role}</td><td>${actions.join(' ')}</td>`;
    tbody.appendChild(tr);
  })
}
async function createUser(){ const form=document.getElementById('userForm'); const fd=new FormData(form); const obj={}; fd.forEach((v,k)=>obj[k]=v); const res=await fetch('/api/users',{method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+token}, body: JSON.stringify(obj)}); if(!res.ok){ alert((await res.json()).error||'Create failed'); return } loadUsers(); }
async function delUser(u){ if(!confirm('Delete '+u+'?')) return; const res=await fetch('/api/users/'+encodeURIComponent(u),{method:'DELETE', headers:{'Authorization':'Bearer '+token}}); if(!res.ok){ alert('Delete failed'); return } loadUsers(); }

// init
window.addEventListener('load', ()=>{
  document.getElementById('btnLogin').onclick = showLogin;
  document.getElementById('btnLogout').onclick = logout;
  document.getElementById('btnAdd').onclick = openAdd;
  document.getElementById('btnUsers').onclick = openUsers;
  document.getElementById('btnExportCSV').onclick = ()=>{ window.location='/api/export/csv' };
  document.getElementById('btnExportPDF').onclick = ()=>{ window.location='/api/export/pdf' };
  document.getElementById('btnChangePw').onclick = ()=>{ openChangePw() };
  document.querySelector('#studentModal .modal-footer .btn-primary').onclick = submitStudent;
  // custom search removed
  // set initial UI
  updateUI();
  // Redirect to login if not authenticated or not admin
  if(!token || role !== 'admin'){
    setAuth(null, null);
    window.location.href = '/?msg=admin_only';
    return;
  }
  loadTable();
});

// Change password UI
function openChangePw(target){
  // if not logged in, prompt to login first
  if(!token){ showLogin(); return }
  ensureUsernameFromToken();
  // if no target specified, default to current user
  const tgt = (typeof target === 'string' && target.trim()) ? target : (username || '');
  document.getElementById('cpTarget').value = tgt;
  // show or hide current password field: required for self-change, not required when admin resetting other
  const cpWrap = document.getElementById('cpCurrentWrap');
  if(role==='admin' && tgt && tgt !== username){ cpWrap.style.display='none'; }
  else { cpWrap.style.display='block'; }
  // clear fields
  const f = document.getElementById('changePwForm'); if(f){ f.reset(); }
  openModal('changePasswordModal');
}

async function submitChangePassword(){
  const form = document.getElementById('changePwForm'); const fd = new FormData(form); const obj = {}; fd.forEach((v,k)=>obj[k]=v);
  const target = (obj.targetUser && obj.targetUser.trim()) ? obj.targetUser : (username || '');
  if(!target){ alert('No target user; please login'); closeModal('changePasswordModal'); return }
  if(!obj.new_password){ alert('Enter new password'); return }
  if(obj.new_password !== obj.confirm_password){ alert('Passwords do not match'); return }
  // Authorization check
  if(target !== username && role !== 'admin'){ alert('Insufficient permissions'); return }
  const payload = { new_password: obj.new_password };
  // include current password only when changing own password
  if(target === username){ if(!obj.current_password){ alert('Enter current password'); return } payload.current_password = obj.current_password }
  const headers = {'Content-Type':'application/json'}; if(token) headers['Authorization']='Bearer '+token;
  const res = await fetch('/api/users/'+encodeURIComponent(target)+'/password', {method:'PUT', headers, body: JSON.stringify(payload)});
  const j = await res.json().catch(()=>({}));
  if(res.status===401){ alert('Not authorized or current password wrong'); setAuth(null,null); showLogin(); return }
  if(!res.ok){ alert(j.error||'Change failed'); return }
  alert('Password changed'); closeModal('changePasswordModal'); if(target===username) setAuth(token, role, username);
}

// Redirect to login if not authenticated
if(!token){
  // allow the register-admin flow to be visible at root; but if user opened /app directly, redirect to '/'
  if(location.pathname === '/app') location.href = '/';
}
