import React from 'react';
import { useSelector } from 'react-redux';
import { Building2, Award, Mail, Sparkles } from 'lucide-react';

export default function HcpProfileCard() {
  const { selectedHcpProfile } = useSelector((state) => state.interaction);

  if (!selectedHcpProfile) {
    return (
      <div className="hcp-profile-card">
        <div className="hcp-info">
          <span style={{ color: 'var(--text-muted)' }}>Loading HCP Profile...</span>
        </div>
      </div>
    );
  }

  const initials = selectedHcpProfile.name
    .replace('Dr. ', '')
    .split(' ')
    .map(n => n[0])
    .join('')
    .substring(0, 2);

  return (
    <div className="hcp-profile-card">
      <div
        className="avatar"
        style={{ backgroundColor: selectedHcpProfile.avatar_color || '#00f2fe' }}
      >
        {initials}
      </div>

      <div className="hcp-info">
        <div className="hcp-name-row">
          <span className="hcp-name">{selectedHcpProfile.name}</span>
          <span className="hcp-specialty-pill">{selectedHcpProfile.specialty}</span>
        </div>

        <div className="hcp-org">
          <Building2 size={13} style={{ display: 'inline', marginRight: '4px', verticalAlign: 'text-bottom' }} />
          {selectedHcpProfile.organization}
        </div>

        <div className="hcp-meta-row">
          <div className="meta-item">
            <Award size={13} style={{ color: 'var(--cyan-accent)' }} />
            <span><strong>{selectedHcpProfile.tier}</strong></span>
          </div>
          <div className="meta-item">
            <Sparkles size={13} style={{ color: 'var(--emerald-accent)' }} />
            <span>Prefers: <strong>{selectedHcpProfile.preferred_channel}</strong></span>
          </div>
          <div className="meta-item">
            <Mail size={13} style={{ color: 'var(--indigo-accent)' }} />
            <span style={{ fontSize: '0.74rem' }}>{selectedHcpProfile.contact_info}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
