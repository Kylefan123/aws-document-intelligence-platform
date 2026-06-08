import { Link, useNavigate } from 'react-router-dom'
import { FileText, LogOut, User } from 'lucide-react'
import type { User as UserType } from '../../types'

interface Props {
  user: UserType
  onLogout: () => void
}

export function Navbar({ user, onLogout }: Props) {
  const navigate = useNavigate()

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  return (
    <nav className="bg-white border-b border-gray-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/dashboard" className="flex items-center gap-2 font-bold text-brand-700 text-lg">
            <FileText className="h-6 w-6" />
            <span>DocIntel</span>
          </Link>

          <div className="flex items-center gap-4">
            <span className="flex items-center gap-1.5 text-sm text-gray-600">
              <User className="h-4 w-4" />
              {user.full_name}
            </span>
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-red-600 transition-colors"
            >
              <LogOut className="h-4 w-4" />
              Sign out
            </button>
          </div>
        </div>
      </div>
    </nav>
  )
}
