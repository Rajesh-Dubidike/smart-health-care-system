import api from './api'; export const symptoms=()=>api.get('/ai/symptoms'); export const analyze=symptoms=>api.post('/ai/symptom-analysis',{symptoms});
