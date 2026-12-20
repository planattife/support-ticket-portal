import { FiLogOut } from 'react-icons/fi'
import './TopBar.css'

type TopBarProps = {
  title: string
  userName: string
  role: string
  onLogout: () => void
}

const TopBar = ({ title, userName, role, onLogout }: TopBarProps) => (
  <div className="top-bar">
    <div className="bar-title">{title}</div>
    <div className="bar-account">
      <div className="bar-user">
        <div className="bar-name">{userName}</div>
        <div className="bar-role">{role}</div>
      </div>
      <button
        type="button"
        className="logout-button"
        aria-label="Log out"
        title="Log out"
        onClick={onLogout}
      >
        <FiLogOut size={18} aria-hidden="true" />
      </button>
    </div>
  </div>
)

export default TopBar
