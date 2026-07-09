import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setSelectedHcp, fetchHcpDetails, resetForm } from '../store/interactionSlice';
import { Stethoscope, RotateCcw, Activity } from 'lucide-react';

export default function Header() {
  const dispatch = useDispatch();
  const { hcps, selectedHcpId } = useSelector((state) => state.interaction);

  const handleHcpChange = (e) => {
    const id = e.target.value;
    dispatch(setSelectedHcp(id));
    dispatch(fetchHcpDetails(id));
  };

  return (
    <header className="header-bar">
      <div className="brand-logo">
        <div className="brand-icon">
          <Stethoscope size={20} />
        </div>
        <span>Nexia Health CRM</span>
        <span className="brand-subtitle">Field Engagement Module</span>
      </div>

      <div className="header-controls">
        <div className="hcp-selector-group">
          <label htmlFor="hcp-select">Target HCP:</label>
          <select
            id="hcp-select"
            className="hcp-dropdown"
            value={selectedHcpId}
            onChange={handleHcpChange}
          >
            {hcps.map((h) => (
              <option key={h.id} value={h.id}>
                {h.name} — {h.specialty} ({h.organization})
              </option>
            ))}
          </select>
        </div>

        <button
          className="btn-secondary"
          onClick={() => dispatch(resetForm())}
          title="Reset Form Fields to Default"
          style={{ display: 'flex', alignItems: 'center', gap: '6px', padding: '6px 14px' }}
        >
          <RotateCcw size={14} />
          <span>Reset Form</span>
        </button>

        <div className="status-badge">
          <div className="status-dot"></div>
          <Activity size={14} />
          <span>AI Copilot Online</span>
        </div>
      </div>
    </header>
  );
}
