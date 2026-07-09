import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchHcps } from './store/interactionSlice';
import Header from './components/Header';
import HcpProfileCard from './components/HcpProfileCard';
import ChatAssistant from './components/ChatAssistant';
import StructuredForm from './components/StructuredForm';

export default function App() {
  const dispatch = useDispatch();
  const { loading, error } = useSelector((state) => state.interaction);

  useEffect(() => {
    dispatch(fetchHcps());
  }, [dispatch]);

  return (
    <div className="app-container">
      <Header />

      <main className="main-workspace">
        {/* Left Panel: HCP Profile + Conversational AI Assistant */}
        <div style={{ display: 'flex', flexDirection: 'column', flex: '1.1', minWidth: '460px', gap: '16px' }}>
          <HcpProfileCard />
          <ChatAssistant />
        </div>

        {/* Right Panel: Live-Syncing Structured Form */}
        <StructuredForm />
      </main>
    </div>
  );
}
