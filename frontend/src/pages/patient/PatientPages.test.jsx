import {render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';
import {describe,expect,it,vi} from 'vitest';
vi.mock('../../services/patientService',()=>({patientDashboard:vi.fn(()=>Promise.resolve({data:{patient:{name:'Asha'},upcoming_appointments:[],pending_reminders:[],recent_prescriptions:[],recent_health_insights:[]}})),prescriptions:vi.fn(),records:vi.fn()}));
vi.mock('../../services/appointmentService',()=>({appointments:vi.fn(),book:vi.fn(),cancelAppointment:vi.fn(),doctors:vi.fn()}));
vi.mock('../../services/aiService',()=>({analyze:vi.fn(),symptoms:vi.fn()}));
vi.mock('../../services/reminderService',()=>({addReminder:vi.fn(),completeReminder:vi.fn(),deleteReminder:vi.fn(),reminders:vi.fn()}));
import {PatientDashboard} from './PatientPages';
describe('Patient dashboard',()=>{it('renders API-backed empty dashboard state',async()=>{render(<MemoryRouter><PatientDashboard/></MemoryRouter>);await waitFor(()=>expect(screen.getByText('Welcome back, Asha')).toBeTruthy());expect(screen.getByText(/No upcoming appointments/)).toBeTruthy()} )});
