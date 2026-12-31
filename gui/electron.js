// gui/electron.js
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { exec } = require('child_process');

function createWindow() {
  const win = new BrowserWindow({
    width: 1200,
    height: 800,
    title: "IMPULSE",
    backgroundColor: '#1e1e2e', // Темный фон, чтобы не мигало белым при загрузке
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  // Загружаем Vite (в dev-режиме)
  const startUrl = process.env.ELECTRON_START_URL || 'http://localhost:5173';
  win.loadURL(startUrl);

  // Открываем инструменты разработчика (по желанию, можно закомментировать)
  // win.webContents.openDevTools();
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

// --- МОСТ К PYTHON ---
// Когда React просит запустить команду, Electron запускает Python-скрипт
ipcMain.handle('run-impulse', async (event, args) => {
  return new Promise((resolve, reject) => {
    // Поднимаемся из папки gui в корень проекта и запускаем backend/main.py
    // Важно: используем python3 из venv, если он есть
    const scriptPath = path.join(__dirname, '..', 'backend', 'main.py');
    const cmd = `python3 "${scriptPath}" ${args}`;
    
    exec(cmd, (error, stdout, stderr) => {
      if (error) {
        resolve({ ok: false, error: stderr || error.message });
      } else {
        resolve({ ok: true, output: stdout });
      }
    });
  });
});