
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from './api/axios'

const categories = ['All', 'Concert', 'Conference', 'Sports', 'Theatre']

const eventStyles = {
  concert: {
    emoji: '🎵',
    gradient: 'from-purple-600 to-pink-500',
  },
  conference: {
    emoji: '💻',
    gradient: 'from-blue-600 to-cyan-500',
  },
  sports: {
    emoji: '🏏',
    gradient: 'from-orange-500 to-red-500',
  },
  theatre: {
    emoji: '🎭',
    gradient: 'from-emerald-600 to-teal-500',
  },
}

const formatEventDate = (dateTime) =>
  new Date(dateTime).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })

const formatEventTime = (dateTime) =>
  new Date(dateTime).toLocaleTimeString('en-IN', {
    hour: 'numeric',
    minute: '2-digit',
  })

function App() {
  const navigate = useNavigate()

  const [events, setEvents] = useState([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('All')
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [ticketCount, setTicketCount] = useState(1)
  const [bookingLoading, setBookingLoading] = useState(false)
  const [bookingMessage, setBookingMessage] = useState('')
  const [bookingError, setBookingError] = useState('')

  // Fetch events
  const fetchEvents = async () => {
    try {
      const response = await api.get('events/')
      setEvents(response.data)
      setError('')
    } catch (err) {
      console.error('Error fetching events:', err)
      setError('Unable to load events. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [])

  // Search and filter events
  const filteredEvents = useMemo(() => {
    return events.filter((event) => {
      const matchesCategory =
        category === 'All' ||
        event.category === category.toLowerCase()

      const searchText =
        `${event.name} ${event.venue} ${event.category}`.toLowerCase()

      return matchesCategory && searchText.includes(search.toLowerCase())
    })
  }, [events, search, category])

  // Open event details
  const openEvent = (event) => {
    setSelectedEvent(event)
    setTicketCount(1)
    setBookingMessage('')
    setBookingError('')
  }

  // Close event details
  const closeEvent = () => {
    setSelectedEvent(null)
    setBookingMessage('')
    setBookingError('')
    setTicketCount(1)
  }

  // Book tickets
  const handleBooking = async () => {
    const token = localStorage.getItem('access_token')

    if (!token) {
      navigate('/login')
      return
    }

    if (!selectedEvent) return

    if (
      ticketCount < 1 ||
      ticketCount > selectedEvent.available_seats
    ) {
      setBookingError('Please select a valid number of tickets.')
      return
    }

    setBookingLoading(true)
    setBookingError('')
    setBookingMessage('')

    try {
      const response = await api.post('bookings/', {
        event: selectedEvent.id,
        ticket_count: Number(ticketCount),
      })

      const updatedEvent = {
        ...selectedEvent,
        available_seats:
          selectedEvent.available_seats - Number(ticketCount),
      }

      setEvents((previousEvents) =>
        previousEvents.map((event) =>
          event.id === selectedEvent.id ? updatedEvent : event
        )
      )

      setSelectedEvent(updatedEvent)

      setBookingMessage(
        `Booking successful! Your booking ID is ${response.data.id}.`
      )
    } catch (err) {
      console.error('Booking error:', err)

      if (err.response?.status === 401) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        setBookingError('Your login session expired. Please log in again.')
        return
      }

      const data = err.response?.data

      const errorMessage =
        data?.detail ||
        data?.error ||
        data?.non_field_errors?.[0] ||
        data?.ticket_count?.[0] ||
        data?.event?.[0] ||
        'Unable to complete booking. Please try again.'

      setBookingError(errorMessage)
    } finally {
      setBookingLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">

      {/* Navigation */}
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">

          <Link to="/" className="flex items-center gap-2">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-600 text-xl text-white">
              🎟
            </span>
            <span className="text-xl font-extrabold tracking-tight">
              Event<span className="text-violet-600">Spot</span>
            </span>
          </Link>

          <div className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">
            <Link to="/" className="text-violet-600">
              Home
            </Link>
            <a href="#events" className="hover:text-violet-600">
              Explore Events
            </a>
            <a href="#about" className="hover:text-violet-600">
              About
            </a>
          </div>

          {/* Navigation links */}
          <div className="flex items-center gap-3">

            <Link
              to="/my-bookings"
              className="rounded-lg px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50"
            >
              My Bookings
            </Link>

            <Link
              to="/login"
              className="hidden rounded-lg px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100 sm:inline-block"
            >
              Login
            </Link>

            <Link
              to="/register"
              className="rounded-lg bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-violet-700"
            >
              Get Started
            </Link>

          </div>
        </nav>
      </header>

      <main>

        {/* Hero section */}
        <section className="bg-gradient-to-br from-slate-950 via-indigo-950 to-violet-900 text-white">
          <div className="mx-auto grid max-w-7xl items-center gap-12 px-5 py-20 md:grid-cols-2 lg:px-8 lg:py-28">

            <div>
              <span className="inline-flex rounded-full border border-violet-300/30 bg-violet-400/10 px-4 py-2 text-sm text-violet-200">
                ✨ Discover experiences near you
              </span>

              <h1 className="mt-6 text-4xl font-extrabold leading-tight tracking-tight sm:text-5xl lg:text-6xl">
                Find Your Next
                <span className="block text-violet-300">
                  Unforgettable
                </span>
                Experience.
              </h1>

              <p className="mt-6 max-w-xl text-base leading-7 text-slate-300 sm:text-lg">
                Discover exciting events, book your tickets easily, and
                create memories that last forever.
              </p>

              <a
                href="#events"
                className="mt-8 inline-flex rounded-xl bg-violet-500 px-7 py-3.5 font-bold text-white shadow-lg shadow-violet-950/30 transition hover:bg-violet-400"
              >
                Explore Events →
              </a>

              <div className="mt-10 flex flex-wrap gap-8">
                <div>
                  <p className="text-2xl font-extrabold">4+</p>
                  <p className="mt-1 text-sm text-slate-400">
                    Event categories
                  </p>
                </div>

                <div>
                  <p className="text-2xl font-extrabold">Easy</p>
                  <p className="mt-1 text-sm text-slate-400">
                    Online booking
                  </p>
                </div>

                <div>
                  <p className="text-2xl font-extrabold">24/7</p>
                  <p className="mt-1 text-sm text-slate-400">
                    Explore anytime
                  </p>
                </div>
              </div>
            </div>

            <div className="flex justify-center">
              <div className="relative flex h-72 w-full max-w-md items-center justify-center overflow-hidden rounded-3xl border border-white/10 bg-white/10 shadow-2xl backdrop-blur sm:h-96">

                <div className="absolute -left-12 -top-12 h-48 w-48 rounded-full bg-fuchsia-500/30 blur-3xl" />
                <div className="absolute -bottom-12 -right-12 h-48 w-48 rounded-full bg-blue-500/30 blur-3xl" />

                <div className="relative text-center">
                  <div className="text-8xl sm:text-9xl">🎫</div>
                  <p className="mt-5 text-xl font-bold">
                    Your next adventure starts here
                  </p>
                  <p className="mt-2 text-sm text-slate-300">
                    Discover. Book. Experience.
                  </p>
                </div>

              </div>
            </div>

          </div>
        </section>

        {/* Events section */}
        <section id="events" className="mx-auto max-w-7xl px-5 py-16 lg:px-8">

          <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">

            <div>
              <p className="text-sm font-bold uppercase tracking-widest text-violet-600">
                What's happening
              </p>

              <h2 className="mt-2 text-3xl font-extrabold tracking-tight sm:text-4xl">
                Explore Events
              </h2>

              <p className="mt-3 text-slate-500">
                Find the perfect event and make your day special.
              </p>
            </div>

            <div className="w-full sm:max-w-sm">
              <label htmlFor="event-search" className="sr-only">
                Search events
              </label>

              <input
                id="event-search"
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search events or venues..."
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-100"
              />
            </div>

          </div>

          {/* Category filters */}
          <div className="mt-8 flex flex-wrap gap-3">
            {categories.map((item) => (
              <button
                key={item}
                onClick={() => setCategory(item)}
                className={`rounded-full px-5 py-2.5 text-sm font-semibold transition ${
                  category === item
                    ? 'bg-violet-600 text-white shadow-md shadow-violet-200'
                    : 'border border-slate-200 bg-white text-slate-600 hover:border-violet-300 hover:text-violet-600'
                }`}
              >
                {item}
              </button>
            ))}
          </div>

          {loading && (
            <p className="mt-12 text-center text-slate-500">
              Loading events...
            </p>
          )}

          {error && (
            <div className="mt-12 rounded-xl bg-red-50 p-5 text-center text-red-600">
              {error}
              <button
                onClick={fetchEvents}
                className="ml-2 font-bold underline"
              >
                Retry
              </button>
            </div>
          )}

          {!loading && !error && (
            <>
              <div className="mt-9 grid gap-7 sm:grid-cols-2 lg:grid-cols-4">

                {filteredEvents.map((event) => (
                  <article
                    key={event.id}
                    className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-xl"
                  >
                    <div
                      className={`flex h-44 items-center justify-center bg-gradient-to-br ${
                        eventStyles[event.category]?.gradient ||
                        'from-violet-600 to-indigo-500'
                      }`}
                    >
                      <span className="text-7xl drop-shadow-lg">
                        {eventStyles[event.category]?.emoji || '🎟️'}
                      </span>
                    </div>

                    <div className="p-5">
                      <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-bold capitalize text-violet-700">
                        {event.category}
                      </span>

                      <h3 className="mt-4 min-h-12 text-lg font-bold">
                        {event.name}
                      </h3>

                      <div className="mt-4 space-y-2 text-sm text-slate-500">
                        <p>📅 {formatEventDate(event.date_time)}</p>
                        <p>🕒 {formatEventTime(event.date_time)}</p>
                        <p>📍 {event.venue}</p>
                        <p>🎟 {event.available_seats} seats available</p>
                      </div>

                      <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4">
                        <div>
                          <p className="text-xs text-slate-400">
                            Starting from
                          </p>
                          <p className="text-xl font-extrabold text-slate-900">
                            ₹{event.ticket_price}
                          </p>
                        </div>

                        <button
                          onClick={() => openEvent(event)}
                          className="rounded-lg bg-violet-600 px-4 py-2.5 text-sm font-bold text-white transition hover:bg-violet-700"
                        >
                          View Details
                        </button>
                      </div>
                    </div>
                  </article>
                ))}

              </div>

              {filteredEvents.length === 0 && (
                <div className="mt-12 rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
                  <p className="text-4xl">🔎</p>

                  <h3 className="mt-4 text-xl font-bold">
                    No events found
                  </h3>

                  <p className="mt-2 text-slate-500">
                    Try another search term or category.
                  </p>

                  <button
                    onClick={() => {
                      setSearch('')
                      setCategory('All')
                    }}
                    className="mt-5 font-semibold text-violet-600 hover:text-violet-800"
                  >
                    Clear filters
                  </button>
                </div>
              )}
            </>
          )}

        </section>

        {/* About section */}
        <section id="about" className="bg-white py-16">
          <div className="mx-auto max-w-7xl px-5 text-center lg:px-8">

            <p className="text-sm font-bold uppercase tracking-widest text-violet-600">
              Simple and convenient
            </p>

            <h2 className="mt-3 text-3xl font-extrabold">
              Booking made easy
            </h2>

            <div className="mt-10 grid gap-8 md:grid-cols-3">

              <div className="rounded-2xl bg-slate-50 p-7">
                <div className="text-4xl">🔍</div>
                <h3 className="mt-4 font-bold">Discover Events</h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Search and explore events by category and venue.
                </p>
              </div>

              <div className="rounded-2xl bg-slate-50 p-7">
                <div className="text-4xl">🎟️</div>
                <h3 className="mt-4 font-bold">Book Tickets</h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Choose your event and reserve your tickets.
                </p>
              </div>

              <div className="rounded-2xl bg-slate-50 p-7">
                <div className="text-4xl">⭐</div>
                <h3 className="mt-4 font-bold">Enjoy Experiences</h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Get ready for memorable moments and experiences.
                </p>
              </div>

            </div>
          </div>
        </section>

      </main>

      {/* Footer */}
      <footer className="bg-slate-950 py-8 text-center text-sm text-slate-400">
        <p>© 2026 EventSpot. Event Ticket Booking System.</p>
        <p className="mt-2">Discover. Book. Experience.</p>
      </footer>

      {/* Event details and booking dialog */}
      {selectedEvent && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-5"
          onClick={closeEvent}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="event-dialog-title"
            className="w-full max-w-md rounded-2xl bg-white p-7 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >

            <div className="flex items-start justify-between">
              <span className="text-5xl">
                {eventStyles[selectedEvent.category]?.emoji || '🎟️'}
              </span>

              <button
                onClick={closeEvent}
                aria-label="Close dialog"
                className="rounded-lg px-3 py-1 text-xl text-slate-500 hover:bg-slate-100"
              >
                ×
              </button>
            </div>

            <h2
              id="event-dialog-title"
              className="mt-5 text-2xl font-extrabold"
            >
              {selectedEvent.name}
            </h2>

            <p className="mt-3 text-sm capitalize text-slate-500">
              {selectedEvent.category} ·{' '}
              {formatEventDate(selectedEvent.date_time)} ·{' '}
              {formatEventTime(selectedEvent.date_time)}
            </p>

            <p className="mt-3 text-sm text-slate-600">
              📍 {selectedEvent.venue}
            </p>

            <p className="mt-3 text-sm text-slate-600">
              🎟 {selectedEvent.available_seats} seats available
            </p>

            <p className="mt-5 text-2xl font-extrabold">
              ₹{selectedEvent.ticket_price}
              <span className="ml-2 text-sm font-normal text-slate-500">
                per ticket
              </span>
            </p>

            {/* Ticket quantity */}
            <div className="mt-5">
              <label
                htmlFor="ticket-count"
                className="mb-2 block text-sm font-semibold text-slate-700"
              >
                Number of tickets
              </label>

              <input
                id="ticket-count"
                type="number"
                min="1"
                max={selectedEvent.available_seats}
                value={ticketCount}
                disabled={bookingLoading || !!bookingMessage}
                onChange={(e) =>
                  setTicketCount(Math.max(1, Number(e.target.value)))
                }
                className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-violet-500 focus:ring-2 focus:ring-violet-100"
              />
            </div>

            {/* Total price */}
            <div className="mt-4 flex justify-between rounded-xl bg-violet-50 p-4">
              <span className="font-medium text-slate-600">
                Total amount
              </span>

              <span className="text-lg font-extrabold text-violet-700">
                ₹{(
                  Number(selectedEvent.ticket_price) * ticketCount
                ).toFixed(2)}
              </span>
            </div>

            {/* Booking success */}
            {bookingMessage && (
              <div className="mt-4 rounded-xl bg-green-50 p-4 text-sm font-semibold text-green-700">
                ✓ {bookingMessage}
              </div>
            )}

            {/* Booking error */}
            {bookingError && (
              <div className="mt-4 rounded-xl bg-red-50 p-4 text-sm text-red-700">
                {bookingError}
              </div>
            )}

            {/* Book button */}
            {!bookingMessage && (
              <button
                onClick={handleBooking}
                disabled={
                  bookingLoading ||
                  selectedEvent.available_seats < 1 ||
                  ticketCount > selectedEvent.available_seats
                }
                className="mt-5 w-full rounded-xl bg-violet-600 py-3 font-bold text-white transition hover:bg-violet-700 disabled:cursor-not-allowed disabled:bg-slate-400"
              >
                {bookingLoading ? 'Booking...' : 'Book Tickets'}
              </button>
            )}

            <button
              onClick={closeEvent}
              className="mt-3 w-full rounded-xl border border-slate-200 py-3 font-semibold text-slate-700 hover:bg-slate-50"
            >
              {bookingMessage ? 'Done' : 'Close'}
            </button>

          </div>
        </div>
      )}

    </div>
  )
}

export default App
