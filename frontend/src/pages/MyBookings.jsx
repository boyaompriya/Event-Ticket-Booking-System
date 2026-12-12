
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/axios'

function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [cancellingId, setCancellingId] = useState(null)

  const fetchBookings = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('bookings/')
      setBookings(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load your bookings. Please log in again.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchBookings()
  }, [])

  const handleCancel = async (bookingId) => {
    const confirmed = window.confirm(
      'Are you sure you want to cancel this booking?'
    )

    if (!confirmed) return

    try {
      setCancellingId(bookingId)
      setError('')
      setMessage('')

      await api.post(`bookings/${bookingId}/cancel/`)

      setMessage(`Booking #${bookingId} cancelled successfully.`)

      await fetchBookings()
    } catch (err) {
      setError(
        err.response?.data?.error ||
        err.response?.data?.detail ||
        'Unable to cancel booking.'
      )
    } finally {
      setCancellingId(null)
    }
  }

  const formatDate = (date) => {
    return new Date(date).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short'
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-lg font-semibold text-slate-600">
          Loading your bookings...
        </p>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-50 px-5 py-10">
      <div className="mx-auto max-w-5xl">

        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">
              My Bookings
            </h1>
            <p className="mt-2 text-slate-500">
              View and manage your event tickets.
            </p>
          </div>

          <Link
            to="/"
            className="rounded-xl bg-indigo-600 px-5 py-3 font-semibold text-white hover:bg-indigo-700"
          >
            Browse Events
          </Link>
        </div>

        {message && (
          <div className="mb-5 rounded-xl bg-green-100 p-4 text-green-800">
            {message}
          </div>
        )}

        {error && (
          <div className="mb-5 rounded-xl bg-red-100 p-4 text-red-700">
            {error}
          </div>
        )}

        {bookings.length === 0 ? (
          <div className="rounded-2xl bg-white p-10 text-center shadow-sm">
            <div className="text-5xl">🎟️</div>
            <h2 className="mt-4 text-xl font-bold text-slate-800">
              No bookings found
            </h2>
            <p className="mt-2 text-slate-500">
              You haven't booked any events yet.
            </p>
            <Link
              to="/"
              className="mt-5 inline-block rounded-xl bg-indigo-600 px-6 py-3 font-semibold text-white"
            >
              Explore Events
            </Link>
          </div>
        ) : (
          <div className="space-y-5">
            {bookings.map((booking) => (
              <div
                key={booking.id}
                className="rounded-2xl bg-white p-6 shadow-sm"
              >
                <div className="flex flex-wrap items-start justify-between gap-4">

                  <div>
                    <h2 className="text-xl font-bold text-slate-900">
                      {booking.event_name}
                    </h2>

                    <p className="mt-2 text-sm text-slate-500">
                      Booking ID: #{booking.id}
                    </p>

                    <p className="mt-2 text-slate-600">
                      📍 {booking.venue}
                    </p>

                    <p className="mt-2 text-slate-600">
                      📅 {formatDate(booking.event_date_time)}
                    </p>
                  </div>

                  <span
                    className={`rounded-full px-4 py-2 text-sm font-semibold ${
                      booking.status === 'confirmed'
                        ? 'bg-green-100 text-green-700'
                        : 'bg-red-100 text-red-700'
                    }`}
                  >
                    {booking.status}
                  </span>
                </div>

                <div className="mt-5 grid grid-cols-1 gap-4 border-t border-slate-100 pt-5 sm:grid-cols-3">
                  <div>
                    <p className="text-sm text-slate-500">
                      Tickets
                    </p>
                    <p className="mt-1 font-bold text-slate-900">
                      {booking.ticket_count}
                    </p>
                  </div>

                  <div>
                    <p className="text-sm text-slate-500">
                      Price per ticket
                    </p>
                    <p className="mt-1 font-bold text-slate-900">
                      ₹{Number(booking.price_at_booking).toFixed(2)}
                    </p>
                  </div>

                  <div>
                    <p className="text-sm text-slate-500">
                      Total amount
                    </p>
                    <p className="mt-1 text-lg font-bold text-indigo-600">
                      ₹{Number(booking.total_amount).toFixed(2)}
                    </p>
                  </div>
                </div>

                {booking.status === 'confirmed' && (
                  <div className="mt-5 flex justify-end">
                    <button
                      onClick={() => handleCancel(booking.id)}
                      disabled={cancellingId === booking.id}
                      className="rounded-xl border border-red-500 px-5 py-2 font-semibold text-red-600 hover:bg-red-50 disabled:opacity-50"
                    >
                      {cancellingId === booking.id
                        ? 'Cancelling...'
                        : 'Cancel Booking'}
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

      </div>
    </div>
  )
}

export default MyBookings
