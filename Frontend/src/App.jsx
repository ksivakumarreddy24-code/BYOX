
import './App.css'

function App() {
  return (
    <div className="app">
      <aside className="sidebar">
        <h2>AdaptiveTrust</h2>
        <p className="subtitle">Zero-Trust Security</p>

        <nav>
          <a className="active" href="#overview">Overview</a>
          <a href="#sessions">Sessions</a>
          <a href="#devices">Devices</a>
          <a href="#alerts">Security Alerts</a>
          <a href="#settings">Settings</a>
        </nav>

        <div className="sidebar-bottom">
          <p>Security Gateway</p>
          <span>● System Online</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h1>Security Overview</h1>
            <p>Monitor access, devices and security activity.</p>
          </div>
          <div className="admin">Admin</div>
        </header>

        <section className="stats" id="overview">
          <div className="stat-card">
            <p>Active Sessions</p>
            <h2>12</h2>
            <span>Currently active</span>
          </div>

          <div className="stat-card">
            <p>Registered Devices</p>
            <h2>08</h2>
            <span>Trusted devices</span>
          </div>

          <div className="stat-card">
            <p>Risk Alerts</p>
            <h2>03</h2>
            <span>Needs attention</span>
          </div>

          <div className="stat-card">
            <p>Gateway Status</p>
            <h2 className="online">Online</h2>
            <span>System operational</span>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel" id="sessions">
            <h2>Recent Sessions</h2>
            <table>
              <thead>
                <tr>
                  <th>User</th>
                  <th>Device</th>
                  <th>Risk</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Doctor A</td>
                  <td>Hospital Tablet</td>
                  <td>Low</td>
                  <td className="allowed">Allowed</td>
                </tr>
                <tr>
                  <td>Nurse B</td>
                  <td>Chrome Browser</td>
                  <td>Medium</td>
                  <td className="monitor">Monitoring</td>
                </tr>
                <tr>
                  <td>Admin C</td>
                  <td>Unknown Device</td>
                  <td>High</td>
                  <td className="blocked">MFA Required</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="panel" id="alerts">
            <h2>Security Alerts</h2>
            <div className="alert">
              <strong>New device detected</strong>
              <p>A new browser attempted to access an account.</p>
            </div>
            <div className="alert">
              <strong>Unusual network</strong>
              <p>A session used an unfamiliar network.</p>
            </div>
            <div className="alert">
              <strong>Verification required</strong>
              <p>Additional authentication is needed.</p>
            </div>
          </div>
        </section>

        <section className="panel devices" id="devices">
          <h2>Device Security</h2>
          <p>Device-bound verification and continuous session monitoring.</p>
          <span className="online">Gateway monitoring enabled</span>
        </section>

        <footer>AdaptiveTrust · Security Dashboard · Development Preview</footer>
      </main>
    </div>
  )
}

export default App