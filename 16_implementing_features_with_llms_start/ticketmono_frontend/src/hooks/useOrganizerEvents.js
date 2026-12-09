import { useQuery } from '@tanstack/react-query'
import { fetchOrganizerEvents } from '../api/events'

export function useOrganizerEvents() {
  return useQuery({
    queryKey: ['events', 'organizer'],
    queryFn: fetchOrganizerEvents,
  })
}
