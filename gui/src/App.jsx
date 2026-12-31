import { useState } from 'react'
import { Terminal, Folder, Search, Settings, User } from 'lucide-react'

function App() {
  const [activeTab, setActiveTab] = useState('search')

  return (
    <div className="flex h-screen w-screen bg-impulse-bg text-impulse-text overflow-hidden">
      
      {/* САЙДБАР (Левая панель) */}
      <div className="w-64 bg-[#181825] border-r border-gray-800 flex flex-col">
        {/* Логотип */}
        <div className="p-4 border-b border-gray-800">
          <h1 className="text-xl font-bold text-impulse-accent tracking-widest">IMPULSE</h1>
          <p className="text-xs text-gray-500 mt-1">Local OSINT</p>
        </div>

        {/* Меню */}
        <div className="flex-1 py-4 flex flex-col gap-1">
          <button 
            onClick={() => setActiveTab('search')}
            className={`flex items-center gap-3 px-4 py-2 hover:bg-gray-800 transition-colors ${activeTab === 'search' ? 'bg-gray-800 border-l-2 border-impulse-accent' : 'text-gray-400'}`}
          >
            <Search size={18} /> Поиск
          </button>
          
          <button 
            onClick={() => setActiveTab('cases')}
            className={`flex items-center gap-3 px-4 py-2 hover:bg-gray-800 transition-colors ${activeTab === 'cases' ? 'bg-gray-800 border-l-2 border-impulse-accent' : 'text-gray-400'}`}
          >
            <Folder size={18} /> Кейсы
          </button>

          <button 
            onClick={() => setActiveTab('assistant')}
            className={`flex items-center gap-3 px-4 py-2 hover:bg-gray-800 transition-colors ${activeTab === 'assistant' ? 'bg-gray-800 border-l-2 border-impulse-accent' : 'text-gray-400'}`}
          >
            <User size={18} /> Помощник
          </button>
        </div>

        {/* Низ */}
        <div className="p-4 border-t border-gray-800 text-xs text-gray-500 flex items-center gap-2">
          <Terminal size={14} /> CLI готов
        </div>
      </div>

      {/* ОСНОВНАЯ ОБЛАСТЬ */}
      <div className="flex-1 flex flex-col p-8 overflow-auto">
        {activeTab === 'search' && (
          <div className="max-w-3xl w-full mx-auto mt-20">
            <h2 className="text-3xl font-bold mb-8">Новое расследование</h2>
            
            <div className="bg-[#181825] p-6 rounded-lg border border-gray-800 shadow-xl">
              <label className="block text-sm text-gray-400 mb-2">Введите ник, почту или домен</label>
              <div className="flex gap-4">
                <input 
                  type="text" 
                  placeholder="vladikmirny" 
                  className="flex-1 bg-[#1e1e2e] border border-gray-700 rounded px-4 py-3 outline-none focus:border-impulse-accent text-white"
                />
                <button className="bg-impulse-accent text-black font-bold px-8 py-3 rounded hover:bg-green-400 transition-colors">
                  Искать
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'cases' && (
          <div>
            <h2 className="text-3xl font-bold mb-8">Мои кейсы</h2>
            <div className="border border-gray-800 rounded-lg p-6 bg-[#181825]">
              <p className="text-gray-400">Кейс <b>default</b> активен</p>
            </div>
          </div>
        )}

        {activeTab === 'assistant' && (
          <div>
            <h2 className="text-3xl font-bold mb-8">ИИ-Помощник</h2>
            <div className="border border-gray-800 rounded-lg p-6 bg-[#181825] h-96 flex items-center justify-center">
              <p className="text-gray-500">Локальная модель Qwen готова к работе...</p>
            </div>
          </div>
        )}
      </div>

    </div>
  )
}

export default App