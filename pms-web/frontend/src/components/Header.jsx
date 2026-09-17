import { getRole, clearSession } from '../api.js';

export default function Header({ onSignOut }) {
  function handleSignOut() {
    clearSession();
    onSignOut();
  }

  return (
    <header className="app-header">
      <h2>Patient Management System</h2>
      <div className="header-right">
        <span className="role-badge">{getRole()}</span>
        <button className="signout-btn" onClick={handleSignOut}>
          Sign Out
        </button>
      </div>
    </header>
  );
}
