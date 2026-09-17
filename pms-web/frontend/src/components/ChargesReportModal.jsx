import { useEffect, useState } from 'react';
import { apiFetch } from '../api.js';

export default function ChargesReportModal({ onClose }) {
  const [charges, setCharges] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch('/api/reports/charges')
      .then((data) => setCharges(data || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const total = charges.reduce((sum, c) => sum + c.total_charges, 0);

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card report-card" onClick={(e) => e.stopPropagation()}>
        <h3>Pending Charges Report</h3>

        {loading && <p>Loading...</p>}
        {error && <p className="error-text">{error}</p>}

        {!loading && !error && (
          <>
            <table className="report-table">
              <thead>
                <tr>
                  <th>Patient</th>
                  <th>Outstanding Balance</th>
                </tr>
              </thead>
              <tbody>
                {charges.map((c, i) => (
                  <tr key={i}>
                    <td>{c.patient_name}</td>
                    <td>${c.total_charges.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="report-total">
              Total Outstanding: <strong>${total.toFixed(2)}</strong>
            </p>
          </>
        )}

        <div className="modal-actions">
          <button type="button" className="cancel-btn" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}