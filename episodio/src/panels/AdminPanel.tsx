import {useState} from 'react';
import {Input} from '@/components/ui/input';
import {ArrowLeft, FileText, Wallet, Cpu, Trash2, Film, Bot, Users} from 'lucide-react';
import {Button} from '@/components/ui/button';
import {Card, CardContent} from '@/components/ui/card';
import {
    getLogsLatest,
    getAiBalance,
    getAiModels,
    clearChatHistory,
    regenerateMovieAi,
    triggerAiBot,
    getAllUsers,
    AdminUser
} from '../utils/api';

interface AdminPanelProps {
    id: string;
    goHome: () => void;
}

type Tab = 'logs' | 'balance' | 'models' | 'movies' | 'users';

const getVariant = (tab: Tab, activeTab: Tab | null): 'default' | 'outline' =>
    activeTab === tab ? 'default' : 'outline';

const AdminPanel: React.FC<AdminPanelProps> = ({id, goHome}) => {
    const [activeTab, setActiveTab] = useState<Tab | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Результаты
    const [logs, setLogs] = useState<string>('');
    const [balance, setBalance] = useState<[string, number][]>([]);
    const [models, setModels] = useState<string[]>([]);
    const [chatCleared, setChatCleared] = useState<number | null>(null);
    const [movieId, setMovieId] = useState<string>('');
    const [selectedModel, setSelectedModel] = useState<string>('');
    const [aiDescription, setAiDescription] = useState<string>('');
    const [aiSent, setAiSent] = useState(false);
    const [users, setUsers] = useState<AdminUser[]>([]);

    const run = async (tab: Tab) => {
        setActiveTab(tab);
        setLoading(true);
        setError(null);
        try {
            if (tab === 'logs') {
                const data = await getLogsLatest(100);
                setLogs(data);
            } else if (tab === 'balance') {
                const data = await getAiBalance();
                setBalance(data);
            } else if (tab === 'models') {
                const data = await getAiModels();
                setModels(data);
            } else if (tab === 'movies') {
                const data = await getAiModels();
                setModels(data);
                if (data.length > 0 && !selectedModel) setSelectedModel(data[0]);
            } else if (tab === 'users') {
                const data = await getAllUsers();
                setUsers(data);
            }

        } catch (e) {
            console.error('Admin request error:', e);
            setError(e instanceof Error ? e.message : 'Ошибка запроса');
        } finally {
            setLoading(false);
        }
    };

    const handleClearChat = async () => {
        if (!window.confirm('Очистить всю историю чата? Это необратимо.')) return;
        setLoading(true);
        setError(null);
        try {
            const count = await clearChatHistory();
            setChatCleared(count);  // ← этого достаточно
        } catch (e) {
            console.error('Clear chat error:', e);
            setError(e instanceof Error ? e.message : 'Ошибка очистки чата');
        } finally {
            setLoading(false);
        }
    };

    const handleRegenerateAi = async () => {
        if (!movieId) return;
        setLoading(true);
        setError(null);
        setAiDescription('');
        try {
            const desc = await regenerateMovieAi(Number(movieId), selectedModel || undefined);
            setAiDescription(desc);
        } catch (e) {
            setError(e instanceof Error ? e.message : 'Ошибка генерации');
        } finally {
            setLoading(false);
        }
    };

    const renderResult = () => {
        if (loading) {
            return (
                <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500"/>
                </div>
            );
        }
        if (error) {
            return (
                <div className="rounded-lg border border-red-800 bg-red-950 px-4 py-3 text-sm text-red-300">
                    {error}
                </div>
            );
        }
        if (!activeTab) {
            return <p className="text-gray-500 text-sm">Выбери действие выше</p>;
        }
        if (activeTab === 'logs') {
            return (
                <pre className="whitespace-pre-wrap break-words text-xs text-gray-300 max-h-[60vh] overflow-y-auto">
                    {logs || 'Логи пусты'}
                </pre>
            );
        }
        if (activeTab === 'balance') {
            if (balance.length === 0) {
                return <p className="text-gray-500 text-sm">Нет данных</p>;
            }
            return (
                <div className="space-y-2">
                    {balance.map(([model, value]) => (
                        <div key={model} className="flex justify-between border-b border-gray-800 pb-2">
                            <span className="text-gray-300">{model}</span>
                            <span className="text-white font-medium">
                                {value.toLocaleString('ru-RU')}
                            </span>
                        </div>
                    ))}
                </div>
            );
        }
        if (activeTab === 'models') {
            if (models.length === 0) {
                return <p className="text-gray-500 text-sm">Нет моделей</p>;
            }
            return (
                <ul className="space-y-2">
                    {models.map((m) => (
                        <li key={m} className="text-gray-300 border-b border-gray-800 pb-2">
                            {m}
                        </li>
                    ))}
                </ul>
            );
        }

        if (activeTab === 'movies') {
            return (
                <div className="space-y-3">
                    <Input
                        placeholder="ID фильма (например, 165)"
                        value={movieId}
                        onChange={(e) => setMovieId(e.target.value)}
                        type="number"
                    />
                    <select
                        value={selectedModel}
                        onChange={(e) => setSelectedModel(e.target.value)}
                        className="w-full bg-gray-800 text-white rounded px-3 py-2 text-sm"
                    >
                        {models.map((m) => (
                            <option key={m} value={m}>{m}</option>
                        ))}
                    </select>
                    <Button onClick={handleRegenerateAi} disabled={loading || !movieId}>
                        Перегенерить AI-описание
                    </Button>
                    {aiDescription && (
                        <div className="bg-gray-800 p-3 rounded text-sm whitespace-pre-wrap text-gray-200">
                            {aiDescription}
                        </div>
                    )}
                </div>
            );
        }
        if (activeTab === 'users') {
            if (users.length === 0) return <p className="text-gray-500 text-sm">Нет пользователей</p>;
            return (
                <ul className="space-y-2">
                    {users.map((u) => (
                        <li key={u.id_vk} className="flex justify-between border-b border-gray-800 pb-2 text-sm">
                            <span
                                className="text-gray-300">{`${u.first_name ?? ''} ${u.last_name ?? ''}`.trim() || `ID ${u.id_vk}`}</span>
                            <span className="text-gray-500">{u.id_vk}</span>
                        </li>
                    ))}
                </ul>
            );
        }


        return null;
    };

    return (
        <div id={id} className="min-h-screen bg-gray-950 text-white p-4 space-y-6">
            <Button variant="ghost" size="sm" onClick={goHome} className="-ml-2">
                <ArrowLeft className="w-4 h-4 mr-1"/> Назад
            </Button>

            <div className="flex items-center gap-3">
                <h1 className="text-2xl font-bold tracking-tight">Админка</h1>
            </div>

            {/* Кнопки действий */}
            <div className="flex flex-wrap gap-2">
                <Button
                    variant={getVariant('logs', activeTab)}
                    size="sm"
                    onClick={() => run('logs')}
                    disabled={loading}
                >
                    <FileText className="w-4 h-4 mr-1"/> Логи
                </Button>
                <Button
                    variant={getVariant('balance', activeTab)}
                    size="sm"
                    onClick={() => run('balance')}
                    disabled={loading}
                >
                    <Wallet className="w-4 h-4 mr-1"/> Баланс AI
                </Button>
                <Button
                    variant={getVariant('models', activeTab)}
                    size="sm"
                    onClick={() => run('models')}
                    disabled={loading}
                >
                    <Cpu className="w-4 h-4 mr-1"/> Модели AI
                </Button>
                <Button
                    variant={getVariant('movies', activeTab)}
                    size="sm"
                    onClick={() => run('movies')}
                    disabled={loading}
                >
                    <Film className="w-4 h-4 mr-1"/> Фильмы
                </Button>
                <Button
                    variant={getVariant('users', activeTab)}
                    size="sm"
                    onClick={() => run('users')}
                    disabled={loading}
                >
                    <Users className="w-4 h-4 mr-1"/> Пользователи
                </Button>
            </div>

            <div className="border-t border-gray-800 pt-4 mt-4">
                <h3 className="text-sm text-red-400 mb-2">Опасные действия</h3>
                <Button
                    variant="outline"
                    size="sm"
                    onClick={handleClearChat}
                    disabled={loading}
                    className="text-red-400 border-red-800 hover:bg-red-950"
                >
                    <Trash2 className="w-4 h-4 mr-1"/> Очистить чат
                </Button>
                {chatCleared !== null && (
                    <p className="text-xs text-gray-400 mt-2">Удалено сообщений: {chatCleared}</p>
                )}
                <Button variant="outline" size="sm" onClick={async () => {
                    setError(null);
                    setAiSent(false);
                    try {
                        await triggerAiBot();
                        setAiSent(true);
                        setTimeout(() => setAiSent(false), 2000);
                    } catch (e) {
                        setError(e instanceof Error ? e.message : 'Ошибка');
                    }
                }} disabled={loading}>
                    <Bot className="w-4 h-4 mr-1"/> Запустить AI в чат
                </Button>
                {aiSent && <p className="text-xs text-green-400 mt-2">задача запущена!</p>}
            </div>

            {/* Результат */}
            <Card className="bg-gray-900 border-gray-800">
                <CardContent className="p-4">
                    {renderResult()}
                </CardContent>
            </Card>
        </div>
    );
};

export default AdminPanel;