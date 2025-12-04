const API = '';
const socket = io();

document.getElementById('loginBtn').onclick = async () => {
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  const role = document.getElementById('role').value;
  const res = await fetch('/api/auth/login', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({email,password})
  });
  const data = await res.json();
  if(res.ok){
    localStorage.setItem('token', data.token);
    localStorage.setItem('role', data.role);
    window.location.href = '/dashboard.html';
  } else {
    document.getElementById('msg').innerText = data.message || 'Login failed';
  }
};

socket.on('notification', (payload) => {
  alert('Notification: ' + payload.title + '\n' + payload.body);
});
