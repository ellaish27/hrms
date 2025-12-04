const socket = io();
const token = localStorage.getItem('token');
const role = localStorage.getItem('role');

if(!token) { window.location.href = '/'; }

async function loadDashboard(){
  const content = document.getElementById('content');
  if(role === 'employee'){
    content.innerHTML = '<h2>Employee Dashboard</h2><p>Welcome.</p>';
  } else if(role === 'hrOfficer'){
    content.innerHTML = '<h2>HR Dashboard</h2><p>Manage employees and approvals.</p>';
    // fetch pending leaves
    const res = await fetch('/api/leaves', {headers:{'Authorization':'Bearer '+token}});
    if(res.ok){
      const leaves = await res.json();
      let html = '<h3>Pending Leaves</h3><ul>';
      leaves.forEach(l => { html += `<li>${l.id} - ${l.leave_type} ${l.start_date} to ${l.end_date} - ${l.status} - <button onclick="approve(${l.id})">Approve</button> <button onclick="deny(${l.id})">Deny</button></li>`});
      html += '</ul>';
      content.innerHTML += html;
    }
  } else if(role === 'admin'){
    content.innerHTML = '<h2>Admin Dashboard</h2><p>Monitor and approve suspensions.</p>';
  }
}

async function approve(id){
  const token = localStorage.getItem('token');
  await fetch('/api/leaves/'+id+'/approve', {method:'PUT', headers:{'Authorization':'Bearer '+token}});
  loadDashboard();
}
async function deny(id){
  const token = localStorage.getItem('token');
  await fetch('/api/leaves/'+id+'/deny', {method:'PUT', headers:{'Authorization':'Bearer '+token}});
  loadDashboard();
}

socket.on('notification', (p) => {
  const badge = document.getElementById('notifBadge');
  badge.innerText = '🔔 •';
  alert('Notification: '+p.title+'\n'+p.body);
});

loadDashboard();
