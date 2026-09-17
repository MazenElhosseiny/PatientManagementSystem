import { useEffect, useState } from 'react';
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

export default function ScheduleAppointmentModal({ onClose, onAdded }) {
  const [patients, setPatients] = useState([]);
  const [clinicians, setClinicians] = useState([]);
  const [patientName, setPatientName] = useState('');
  const [clinicianName, setClinicianName] = useState('');
  const [date, setDate] = useState('');
  const [time, setTime] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  function toBackendFormat() {
    if (!date || !time) return '';
    return `${date} ${time}:00`;
  }

  useEffect(() => {
    Promise.all([apiFetch('/api/patients'), apiFetch('/api/clinicians')])
      .then(([patientList, clinicianList]) => {
        setPatients(patientList || []);
        setClinicians(clinicianList || []);
        if (patientList?.length) setPatientName(patientList[0]);
        if (clinicianList?.length) setClinicianName(clinicianList[0]);
      })
      .catch((err) => setError(err.message));
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await apiFetch('/api/appointments', {
        method: 'POST',
        body: JSON.stringify({
          patient_name: patientName,
          clinician_name: clinicianName,
          date_time: toBackendFormat(),
        }),
      });
      onAdded();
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
        <h3>Schedule Appointment</h3>

        <label>
          Patient
          <select value={patientName} onChange={(e) => setPatientName(e.target.value)}>
            {patients.map((p) => (
              <option key={p} value={p}>{p}</option>
            ))}
          </select>
        </label>

        <label>
          Clinician
          <select value={clinicianName} onChange={(e) => setClinicianName(e.target.value)}>
            {clinicians.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>

        <label>
          Date
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
        </label>

        <label>
          Time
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
            {submitting ? 'Scheduling...' : 'Confirm Appointment'}
          </button>
        </div>
      </form>
    </div>
  );
}
