import { useState } from 'react';
import { apiFetch } from '../api.js';

const TIME_OPTIONS = Array.from({ length: 96 }, (_, i) => {
  const totalMinutes = i * 15;
  const hours24 = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  const value = `${String(hours24).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`;

  const hours12 = hours24 % 12 === 0 ? 12 : hours24 % 12;
  const ampm = hours24 < 12 ? 'AM' : 'PM';
  const label = `${hours12}:${String(minutes).padStart(2, '0')} ${ampm}`;

  return { value, label };
});

export default function RescheduleModal({ appointment, onClose, onUpdated }) {
  const [oldDateTimeStr] = useState(appointment.appt_time);
  const [datePart, timePart] = oldDateTimeStr.split(' ');
  const [date, setDate] = useState(datePart || '');
  const [time, setTime] = useState(timePart ? timePart.slice(0, 5) : '');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  function toBackendFormat() {
    if (!date || !time) return '';
    return `${date} ${time}:00`;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await apiFetch('/api/appointments/datetime', {
        method: 'PATCH',
        body: JSON.stringify({
          patient_name: appointment.patient_name,
          old_date_time: oldDateTimeStr,
          new_date_time: toBackendFormat(),
        }),
      });
      onUpdated();
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <form className="modal-card" onClick={(e) => e.stopPropagation()} onSubmit={handleSubmit}>
        <h3>Reschedule Appointment</h3>
        <p className="modal-subtext">
          {appointment.patient_name} with {appointment.clinician_name}
        </p>

        <label>
          New Date
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
        </label>

        <label>
          New Time
          <select value={time} onChange={(e) => setTime(e.target.value)}>
            <option value="">Select a time</option>
            {TIME_OPTIONS.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </label>

        {error && <p className="error-text">{error}</p>}

        <div className="modal-actions">
          <button type="button" className="cancel-btn" onClick={onClose} disabled={submitting}>
            Cancel
          </button>
          <button type="submit" className="save-btn" disabled={submitting}>
            {submitting ? 'Saving...' : 'Save New Time'}
          </button>
        </div>
      </form>
    </div>
  );
}