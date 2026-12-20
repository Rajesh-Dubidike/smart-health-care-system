import {render,screen,fireEvent,waitFor} from '@testing-library/react';
import {describe,expect,it,vi} from 'vitest';
vi.mock('../../services/notificationService',()=>({notifications:vi.fn(()=>Promise.resolve({data:{unread_count:2,notifications:[{id:1,title:'Appointment confirmed',message:'Your appointment is confirmed.',created_at:'2026-01-01T10:00:00',is_read:false}]}})),readNotification:vi.fn(),readAll:vi.fn(),deleteNotification:vi.fn()}));
import Notifications from './Notifications';
describe('Notifications',()=>{it('renders unread count and notification details',async()=>{render(<Notifications/>);await waitFor(()=>expect(screen.getByText('Bell (2)')).toBeTruthy());fireEvent.click(screen.getByText('Bell (2)'));expect(screen.getByText('Appointment confirmed')).toBeTruthy()})});
