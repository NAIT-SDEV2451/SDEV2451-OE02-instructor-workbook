import { describe, it, expect } from 'vitest'
import { screen, waitFor } from '@testing-library/react'
import { http, HttpResponse } from 'msw'

import OrganizerEventsPage from '../pages/organizer/OrganizerEventsPage'
import { renderWithProviders } from '../test/renderWithProviders'
import { server } from '../test/server'

const ORGANIZER_EVENTS_URL = 'http://localhost:8000/api/v1/events/organizer/'

describe('OrganizerEventsPage', () => {
  it('shows a loading spinner while events are loading', () => {
    const { container } = renderWithProviders(<OrganizerEventsPage />)

    expect(container.querySelector('.loading-spinner')).toBeInTheDocument()
  })

  it('renders each event with its sales once loading finishes', async () => {
    renderWithProviders(<OrganizerEventsPage />)

    await waitFor(() => {
      expect(screen.getByText('Indie Rock Night')).toBeInTheDocument()
      expect(screen.getByText('Jazz Brunch')).toBeInTheDocument()
      expect(screen.getByText('The Aurora Room')).toBeInTheDocument()
      expect(screen.getByText('$90.00')).toBeInTheDocument()
      expect(screen.getByText('$60.50')).toBeInTheDocument()
    })
  })

  it('shows the totals for tickets sold and revenue', async () => {
    renderWithProviders(<OrganizerEventsPage />)

    await waitFor(() => {
      expect(screen.getByText('5')).toBeInTheDocument()
      expect(screen.getByText('$150.50')).toBeInTheDocument()
    })
  })

  it('shows an error message if the request fails', async () => {
    server.use(
      http.get(ORGANIZER_EVENTS_URL, () => {
        return HttpResponse.json({ detail: 'Server error' }, { status: 500 })
      })
    )

    renderWithProviders(<OrganizerEventsPage />)

    await waitFor(() => {
      expect(
        screen.getByText('Failed to load your events. Please try again later.')
      ).toBeInTheDocument()
    })
  })

  it('shows a message when the organizer has no events', async () => {
    server.use(
      http.get(ORGANIZER_EVENTS_URL, () => {
        return HttpResponse.json([])
      })
    )

    renderWithProviders(<OrganizerEventsPage />)

    await waitFor(() => {
      expect(screen.getByText("You don't have any events yet.")).toBeInTheDocument()
    })
  })
})
