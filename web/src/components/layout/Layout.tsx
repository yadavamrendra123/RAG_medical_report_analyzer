import { LayoutDashboard, FileText, Users, Settings, LogOut } from 'lucide-react';
import { Link, Outlet } from 'react-router-dom';

const SidebarItem = ({ icon: Icon, label, to }: { icon: any, label: string, to: string }) => (
    <Link to={to} className="flex items-center space-x-3 px-4 py-3 text-gray-400 hover:bg-gray-800 hover:text-white transition-colors rounded-lg mx-2">
        <Icon size={20} />
        <span className="font-medium">{label}</span>
    </Link>
);

export const Layout = () => {
    return (
        <div className="flex h-screen bg-background text-primary">
            {/* Sidebar */}
            <aside className="w-64 bg-[#111827] text-white flex flex-col border-r border-gray-800">
                <div className="p-6 border-b border-gray-800">
                    <h1 className="text-xl font-bold tracking-tight text-white">MediRag<span className="text-accent">.ai</span></h1>
                </div>

                <nav className="flex-1 py-6 space-y-1">
                    <SidebarItem icon={LayoutDashboard} label="Dashboard" to="/" />
                    <SidebarItem icon={Users} label="Patients" to="/patients" />
                    <SidebarItem icon={FileText} label="Documents" to="/documents" />
                </nav>

                <div className="p-4 border-t border-gray-800">
                    <SidebarItem icon={Settings} label="Settings" to="/settings" />
                    <button className="flex items-center space-x-3 px-4 py-3 text-gray-400 hover:text-white w-full">
                        <LogOut size={20} />
                        <span>Logout</span>
                    </button>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-auto bg-slate-50">
                <header className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-8 sticky top-0 z-10">
                    <h2 className="text-lg font-semibold text-gray-800">Medical Report Viewer</h2>
                    <div className="flex items-center space-x-4">
                        <div className="w-8 h-8 rounded-full bg-accent/10 text-accent flex items-center justify-center font-bold">
                            DR
                        </div>
                    </div>
                </header>
                <div className="p-8 max-w-7xl mx-auto">
                    <Outlet />
                </div>
            </main>
        </div>
    );
};
