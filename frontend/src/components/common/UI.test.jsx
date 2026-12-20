import {render,screen} from '@testing-library/react';
import {describe,expect,it} from 'vitest';
import {Empty} from './UI';
describe('Empty state',()=>{it('shows user-visible content',()=>{render(<Empty>No reminders.</Empty>);expect(screen.getByText('No reminders.')).toBeTruthy()})});
