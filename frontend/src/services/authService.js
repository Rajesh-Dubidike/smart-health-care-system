import api from './api'; export const login=data=>api.post('/auth/login',data); export const register=(kind,data)=>api.post(`/auth/register/${kind}`,data); export const me=()=>api.get('/auth/me');
