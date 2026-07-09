import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { updateFormField, submitFormInteraction, resetForm, clearSyncPulse } from '../store/interactionSlice';
import { FileCheck, Sparkles, Plus, X, Calendar, CheckCircle2, Clock, History, AlertCircle } from 'lucide-react';

export default function StructuredForm() {
  const dispatch = useDispatch();
  const [newTopicInput, setNewTopicInput] = useState('');
  const [submitMessage, setSubmitMessage] = useState(null);

  const {
    formData,
    syncHighlight,
    interactionHistory,
    followupTasks
  } = useSelector((state) => state.interaction);

  // Auto-clear sync pulse after 2.5 seconds
  useEffect(() => {
    if (syncHighlight) {
      const timer = setTimeout(() => {
        dispatch(clearSyncPulse());
      }, 2500);
      return () => clearTimeout(timer);
    }
  }, [syncHighlight, dispatch]);

  const handleChange = (field, value) => {
    dispatch(updateFormField({ field, value }));
  };

  const handleAddTopic = (e) => {
    e.preventDefault();
    if (newTopicInput.trim() && !formData.topics_discussed.includes(newTopicInput.trim())) {
      const updated = [...formData.topics_discussed, newTopicInput.trim()];
      handleChange('topics_discussed', updated);
      setNewTopicInput('');
    }
  };

  const handleRemoveTopic = (topicToRemove) => {
    const updated = formData.topics_discussed.filter(t => t !== topicToRemove);
    handleChange('topics_discussed', updated);
  };

  const handleSubmitFinal = (e) => {
    e.preventDefault();
    const payload = {
      ...formData,
      status: 'Submitted'
    };
    dispatch(submitFormInteraction(payload)).then((res) => {
      if (res.meta.requestStatus === 'fulfilled') {
        setSubmitMessage({ type: 'success', text: `Interaction logged successfully! Log ID: ${res.payload.id}` });
        setTimeout(() => {
          setSubmitMessage(null);
          dispatch(resetForm());
        }, 3000);
      }
    });
  };

  const handleSaveDraft = (e) => {
    e.preventDefault();
    setSubmitMessage({ type: 'info', text: 'Draft saved in local state ready for AI refinement or review.' });
    setTimeout(() => setSubmitMessage(null), 2500);
  };

  return (
    <div className={`panel right-panel ${syncHighlight ? 'sync-highlight' : ''}`}>
      <div className="panel-header">
        <div className="panel-title">
          <FileCheck size={18} />
          <span>Structured Interaction Form</span>
          {syncHighlight && (
            <span className="ai-extracted-badge animate-slide-in">
              <Sparkles size={11} style={{ display: 'inline', marginRight: '3px' }} />
              Auto-Synced via AI
            </span>
          )}
        </div>
        <div style={{ fontSize: '0.8rem', fontWeight: '600', color: 'var(--text-muted)' }}>
          Status: <span style={{ color: formData.status === 'Submitted' ? 'var(--emerald-accent)' : 'var(--amber-accent)' }}>{formData.status}</span>
        </div>
      </div>

      {submitMessage && (
        <div style={{
          padding: '12px 20px',
          margin: '12px 26px 0 26px',
          borderRadius: '10px',
          backgroundColor: submitMessage.type === 'success' ? 'rgba(0, 235, 199, 0.15)' : 'rgba(79, 172, 254, 0.15)',
          border: `1px solid ${submitMessage.type === 'success' ? 'var(--emerald-accent)' : 'var(--indigo-accent)'}`,
          color: 'var(--text-main)',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          fontSize: '0.88rem'
        }}>
          <CheckCircle2 size={16} style={{ color: submitMessage.type === 'success' ? 'var(--emerald-accent)' : 'var(--indigo-accent)' }} />
          <span>{submitMessage.text}</span>
        </div>
      )}

      {/* Form Content */}
      <form className="form-content-area" onSubmit={handleSubmitFinal}>
        <div className="form-grid">
          {/* Date */}
          <div className="form-group">
            <label htmlFor="interaction_date">
              <span>Interaction Date</span>
              <Calendar size={13} style={{ color: 'var(--text-muted)' }} />
            </label>
            <input
              id="interaction_date"
              type="date"
              className="form-input"
              value={formData.interaction_date}
              onChange={(e) => handleChange('interaction_date', e.target.value)}
            />
          </div>

          {/* Type */}
          <div className="form-group">
            <label htmlFor="interaction_type">Engagement Channel</label>
            <select
              id="interaction_type"
              className="form-select"
              value={formData.interaction_type}
              onChange={(e) => handleChange('interaction_type', e.target.value)}
            >
              <option value="In-Person">In-Person Touchpoint</option>
              <option value="Virtual">Virtual / Teleconference</option>
              <option value="Dinner/Lunch">Dinner / Lunch Meeting</option>
              <option value="Email">Email Communication</option>
              <option value="Phone">Phone Call</option>
            </select>
          </div>

          {/* Topics Discussed */}
          <div className="form-group full-width">
            <label>Topics Discussed (Tags)</label>
            <div className="topics-tags-box">
              {formData.topics_discussed && formData.topics_discussed.map((t, i) => (
                <div key={i} className="topic-tag animate-slide-in">
                  <span>{t}</span>
                  <button
                    type="button"
                    className="topic-remove-btn"
                    onClick={() => handleRemoveTopic(t)}
                  >
                    <X size={12} />
                  </button>
                </div>
              ))}
              <div style={{ display: 'flex', gap: '6px', flex: '1', minWidth: '150px' }}>
                <input
                  type="text"
                  placeholder="Add topic e.g. Efficacy..."
                  style={{ background: 'transparent', border: 'none', color: 'var(--text-main)', outline: 'none', fontSize: '0.86rem', flex: '1' }}
                  value={newTopicInput}
                  onChange={(e) => setNewTopicInput(e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter') handleAddTopic(e); }}
                />
                <button
                  type="button"
                  onClick={handleAddTopic}
                  style={{ background: 'rgba(255,255,255,0.08)', border: 'none', borderRadius: '6px', color: 'var(--cyan-accent)', padding: '2px 8px', cursor: 'pointer', fontSize: '0.78rem' }}
                >
                  <Plus size={12} />
                </button>
              </div>
            </div>
          </div>

          {/* Samples Dropped */}
          <div className="form-group full-width">
            <label htmlFor="samples_dropped">Samples Dropped / Educational Kits Left</label>
            <input
              id="samples_dropped"
              type="text"
              className="form-input"
              placeholder="e.g. CardioVex 10mg x15 or None"
              value={formData.samples_dropped}
              onChange={(e) => handleChange('samples_dropped', e.target.value)}
            />
          </div>

          {/* Sentiment */}
          <div className="form-group full-width">
            <label>Observed HCP Sentiment</label>
            <div className="sentiment-grid">
              {['Positive', 'Neutral', 'Skeptical'].map((s) => (
                <div
                  key={s}
                  className={`sentiment-card ${formData.sentiment === s ? 'active ' + s : ''}`}
                  onClick={() => handleChange('sentiment', s)}
                >
                  <span>{s === 'Positive' ? '😊' : s === 'Neutral' ? '😐' : '🧐'}</span>
                  <span>{s}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Summary Notes */}
          <div className="form-group full-width">
            <label htmlFor="summary">
              <span>Discussion Summary & Clinical Notes</span>
            </label>
            <textarea
              id="summary"
              className="form-textarea"
              placeholder="Detailed discussion summary and clinical insights auto-populated from conversation or entered manually..."
              value={formData.summary}
              onChange={(e) => handleChange('summary', e.target.value)}
              rows={4}
            />
          </div>

          {/* Next Steps */}
          <div className="form-group full-width">
            <label htmlFor="next_steps">Agreed Next Steps & Action Items</label>
            <textarea
              id="next_steps"
              className="form-textarea"
              placeholder="Action items or follow-ups identified during the interaction..."
              value={formData.next_steps}
              onChange={(e) => handleChange('next_steps', e.target.value)}
              rows={2}
            />
          </div>
        </div>

        {/* Past Interaction History Drawer inside bottom right */}
        <div className="history-section">
          <div className="history-title">
            <History size={15} style={{ color: 'var(--cyan-accent)' }} />
            <span>Past Logged Interactions with HCP ({interactionHistory.length})</span>
          </div>

          {interactionHistory.length === 0 ? (
            <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>No previous interactions recorded for this HCP yet.</div>
          ) : (
            interactionHistory.slice(0, 3).map((log) => (
              <div key={log.id} className="history-card">
                <div className="history-header">
                  <span>{log.interaction_type} — {log.interaction_date}</span>
                  <span style={{
                    color: log.sentiment === 'Positive' ? 'var(--emerald-accent)' : log.sentiment === 'Neutral' ? 'var(--amber-accent)' : 'var(--rose-accent)',
                    fontSize: '0.78rem'
                  }}>
                    {log.sentiment}
                  </span>
                </div>
                <div className="history-body">{log.summary}</div>
                {log.topics_discussed && log.topics_discussed.length > 0 && (
                  <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '6px' }}>
                    {log.topics_discussed.map((t, idx) => (
                      <span key={idx} style={{ fontSize: '0.7rem', padding: '2px 6px', borderRadius: '4px', background: 'rgba(255,255,255,0.06)', color: '#7dd3fc' }}>
                        {t}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </form>

      {/* Footer Buttons */}
      <div className="form-footer">
        <button type="button" className="btn-secondary" onClick={handleSaveDraft}>
          <Clock size={15} style={{ display: 'inline', marginRight: '5px', verticalAlign: 'text-bottom' }} />
          Save as Draft
        </button>
        <button type="submit" className="btn-primary" onClick={handleSubmitFinal}>
          <CheckCircle2 size={16} />
          Submit Final Interaction
        </button>
      </div>
    </div>
  );
}
