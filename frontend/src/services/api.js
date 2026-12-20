import axios from 'axios';
const api=axios.create({baseURL:import.meta.env.VITE_API_BASE_URL||'http://localhost:5000/api',headers:{'Content-Type':'application/json'}});
api.interceptors.request.use(config=>{const token=localStorage.getItem('access_token');if(token)config.headers.Authorization=`Bearer ${token}`;return config});
api.interceptors.response.use(r=>r,async error=>{if(error.response?.status===401){localStorage.removeItem('access_token');localStorage.removeItem('refresh_token');if(!location.pathname.startsWith('/login'))location.assign('/login')}return Promise.reject(error)});
export const message=e=>e.response?.data?.error?.message||e.response?.data?.error||e.message||'Something went wrong.'; export default api;
