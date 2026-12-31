// gui/preload.js
const { contextBridge, ipcRenderer } = require('electron');

// Открываем React-коду доступ к функции runImpulse
contextBridge.exposeInMainWorld('api', {
  runImpulse: (args) => ipcRenderer.invoke('run-impulse', args)
});