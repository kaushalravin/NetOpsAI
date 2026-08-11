import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import Navbar from "./Navbar";

export default function AppLayout() {
  return (
    <div className="app">
      <Sidebar />
      <main className="main">
        <Navbar />
        <div className="page"><Outlet /></div>
      </main>
    </div>
  );
}