import {
  BrowserRouter,
  Routes,
  Route
} from 'react-router-dom'

import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'

import ChatPage from './pages/ChatPage'
import KnowledgePage from './pages/KnowledgePage'
import HistoryPage from './pages/HistoryPage'
import DashboardPage from './pages/DashboardPage'
import ArchitecturePage from './pages/ArchitecturePage'

function App() {

  return (
    <BrowserRouter>

      <div className="flex h-screen overflow-hidden
                      bg-[#0b1120] text-slate-200">

        <Sidebar />

        <div className="flex flex-col flex-1 min-w-0">

          <Header />

          <Routes>

            <Route path="/" element={<ChatPage />} />

            <Route
              path="/knowledge"
              element={<KnowledgePage />}
            />

            <Route
              path="/history"
              element={<HistoryPage />}
            />

            <Route
              path="/dashboard"
              element={<DashboardPage />}
            />

            <Route
              path="/architecture"
              element={<ArchitecturePage />}
            />

          </Routes>

        </div>

      </div>

    </BrowserRouter>
  )
}

export default App