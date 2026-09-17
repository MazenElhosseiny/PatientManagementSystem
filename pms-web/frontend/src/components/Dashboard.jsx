import { useEffect, useState } from 'react';
import Header from './Header.jsx';
import AddPatientModal from './AddPatientModal.jsx';
import ScheduleAppointmentModal from './ScheduleAppointmentModal.jsx';
import { apiFetch, getRole } from '../api.js';
import RescheduleModal from './RescheduleModal.jsx';
import ChargesReportModal from './ChargesReportModal.jsx';

export default function Dashboard({ onSignOut }) {
  const [appointments, setAppointments] = useState([]);
  const [error, setError] = useState('');
  const [editingIndex, setEditingIndex] = useState(null);
  const [draftNotes, setDraftNotes] = useState('');
  const [saving, setSaving] = useState(false);
  const [showAddPatient, setShowAddPatient] = useState(false);
  const [showSchedule, setShowSchedule] = useState(false);
  const [reschedulingAppt, setReschedulingAppt] = useState(null);
  const [showReport, setShowReport] = useState(false);

  const role = getRole();
  const isClinician = role === 'Clinician';
  const isPCC = role === 'PCC';

  function loadAppointments() {
    apiFetch('/api/appointments')
      .then((data) => setAppointments(data || []))
      .catch((err) => setError(err.message));
  }

  useEffect(() => {
    loadAppointments();
  }, []);

  function startEditing(i, currentNotes) {
    setEditingIndex(i);
    setDraftNotes(currentNotes || '');
    setError('');
  }

  function cancelEditing() {
    setEditingIndex(null);
    setDraftNotes('');
  }

  async function saveNotes(appt) {
    setSaving(true);
    setError('');
    try {
      await apiFetch('/api/appointments/notes', {
        method: 'PATCH',
        body: JSON.stringify({
          patient_name: appt.patient_name,
          date_time: appt.appt_time,
          notes: draftNotes,
        }),
      });
      setEditingIndex(null);
      loadAppointments();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function deleteAppointment(appt) {
    if (!window.confirm(`Delete appointment for ${appt.patient_name}?`)) return;
    setError('');
    try {
      await apiFetch('/api/appointments', {
        method: 'DELETE',
        body: JSON.stringify({
          patient_name: appt.patient_name,
          date_time: appt.appt_time,
        }),
      });
      loadAppointments();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="dashboard">
      <Header onSignOut={onSignOut} />

      <main className="dashboard-content">
        {isPCC && (
          <div className="toolbar">
            <button className="primary-btn" onClick={() => setShowAddPatient(true)}>
              Add Patient
            </button>
            <button className="primary-btn" onClick={() => setShowSchedule(true)}>
              Schedule Appointment
            </button>
            <button className="primary-btn" onClick={() => setShowReport(true)}>
              Charges Report
            </button>
          </div>
        )}

        {error && <p className="error-text">{error}</p>}

        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Patient</th>
              <th>Clinician</th>
              <th>Status</th>
              <th>Notes</th>
              {(isClinician || isPCC) && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {appointments.map((a, i) => (
              <tr key={i}>
                <td>{a.appt_time}</td>
                <td>{a.patient_name}</td>
                <td>{a.clinician_name}</td>
                <td>{a.confirmed ? 'Confirmed' : 'Pending'}</td>
                <td>
                  {editingIndex === i ? (
                    <textarea
                      className="notes-input"
                      value={draftNotes}
                      onChange={(e) => setDraftNotes(e.target.value)}
                      rows={3}
                    />
                  ) : (
                    a.notes
                  )}
                </td>
                {(isClinician || isPCC) && (
                  <td>
                    {isClinician && (
                      editingIndex === i ? (
                        <>
                          <button
                            className="save-btn"
                            onClick={() => saveNotes(a)}
                            disabled={saving}
                          >
                            {saving ? 'Saving...' : 'Save'}
                          </button>
                          <button className="cancel-btn" onClick={cancelEditing} disabled={saving}>
                            Cancel
                          </button>
                        </>
                      ) : (
                        <button className="edit-btn" onClick={() => startEditing(i, a.notes)}>
                          Edit Notes
                        </button>
                      )
                    )}
                    {isPCC && (
                      <>
                        <button className="edit-btn" onClick={() => setReschedulingAppt(a)}>
                          Edit Time
                        </button>
                        <button className="delete-btn" onClick={() => deleteAppointment(a)}>
                          Delete
                        </button>
                      </>
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </main>

      {showAddPatient && (
        <AddPatientModal
          onClose={() => setShowAddPatient(false)}
          onAdded={loadAppointments}
        />
      )}
      {showSchedule && (
        <ScheduleAppointmentModal
          onClose={() => setShowSchedule(false)}
          onAdded={loadAppointments}
        />
      )}
      {reschedulingAppt && (
        <RescheduleModal
          appointment={reschedulingAppt}
          onClose={() => setReschedulingAppt(null)}
          onUpdated={loadAppointments}
        />
      )}
      {showReport && <ChargesReportModal onClose={() => setShowReport(false)} />}
    </div>
  );
}
