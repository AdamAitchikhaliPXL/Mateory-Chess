import type { Game } from './types';

function openDatabase(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('mateory', 1);
    request.onupgradeneeded = () => {
      const db = request.result;
      const games = db.createObjectStore('games', { keyPath: 'id', autoIncrement: true });
      games.createIndex('identity', 'identity', { unique: true });
      db.createObjectStore('settings');
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
    request.onblocked = () => reject(Error('Opslag niet beschikbaar.'));
  });
}

let connection: Promise<IDBDatabase> | undefined;
export async function storage() {
  connection ??= openDatabase();
  const db = await connection;
  function write(name: string, action: (store: IDBObjectStore) => void): Promise<void> {
    return new Promise((resolve, reject) => {
      const tx = db.transaction(name, 'readwrite');
      tx.oncomplete = () => resolve();
      tx.onabort = () => reject(tx.error);
      action(tx.objectStore(name));
    });
  }
  function read<T>(store: string, key?: IDBValidKey): Promise<T> {
    return new Promise((resolve, reject) => {
      const table = db.transaction(store).objectStore(store);
      const request = key === undefined ? table.getAll() : table.get(key);
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }
  async function saveGame(game: Game) {
    const h = game.headers;
    const identity = JSON.stringify([
      h.White,
      h.Black,
      h.Date,
      h.Result,
      h.TimeControl,
      h.UTCTime,
      game.initial,
      game.moves.map((m) => m.uci),
    ]);
    let id = 0;
    await write('games', (table) => {
      const lookup = table.index('identity').getKey(identity);
      lookup.onsuccess = () => {
        const { id: oldId, ...fields } = game;
        const record = { ...fields, identity, engine: 'Stockfish 18 Lite' };
        const request =
          lookup.result === undefined
            ? table.add(record)
            : table.put({ ...record, id: lookup.result });
        request.onsuccess = () => (id = Number(request.result));
      };
    });
    return id;
  }
  return {
    saveGame,
    games: () => read<Game[]>('games'),
    remove: (id: number) => write('games', (table) => table.delete(id)),
    settings: () => read<object>('settings', 'profile'),
    saveSettings: (value: object) => write('settings', (table) => table.put(value, 'profile')),
  };
}
