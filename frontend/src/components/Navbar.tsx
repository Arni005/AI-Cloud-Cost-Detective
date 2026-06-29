import React from 'react'
import { useNavigate } from 'react-router-dom'

interface NavbarProps {
  onLogout: () => void
}

function Navbar({ onLogout }: NavbarProps) {
  const navigate = useNavigate()

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user_id')
    onLogout()
    navigate('/login')
  }

  return (
    <nav className="bg-slate-800 border-b border-slate-700 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-8 py-4 flex justify-between items-center">
        <div className="flex items-center gap-8">
          <h1 className="text-2xl font-bold text-white">
            <a href="/dashboard" className="hover:text-blue-400 transition-colors">
              AI Cloud Cost Detective
            </a>
          </h1>
          <div className="hidden md:flex gap-6">
            <a href="/dashboard" className="text-gray-300 hover:text-white transition-colors">
              Dashboard
            </a>
            <a href="/history" className="text-gray-300 hover:text-white transition-colors">
              History
            </a>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors"
        >
          Logout
        </button>
      </div>
    </nav>
  )
}

export default Navbar
