import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API_BASE = '/api';

export const fetchHcps = createAsyncThunk('interaction/fetchHcps', async () => {
  const response = await fetch(`${API_BASE}/hcps`);
  if (!response.ok) throw new Error('Failed to fetch HCP list');
  return await response.json();
});

export const fetchHcpDetails = createAsyncThunk('interaction/fetchHcpDetails', async (hcpId) => {
  const response = await fetch(`${API_BASE}/hcps/${hcpId}`);
  if (!response.ok) throw new Error('Failed to fetch HCP details');
  return await response.json();
});

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChatMessage',
  async ({ hcpId, message, currentFormState, chatHistory }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          hcp_id: hcpId,
          message,
          current_form_state: currentFormState,
          chat_history: chatHistory.map(m => ({
            id: m.id,
            role: m.role,
            content: m.content,
            timestamp: m.timestamp
          }))
        }),
      });
      if (!response.ok) {
        const errData = await response.json();
        return rejectWithValue(errData.detail || 'Error communicating with LangGraph AI agent');
      }
      return await response.json();
    } catch (err) {
      return rejectWithValue(err.message || 'Network error communicating with server');
    }
  }
);

export const submitFormInteraction = createAsyncThunk(
  'interaction/submitForm',
  async (formData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE}/interactions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      if (!response.ok) throw new Error('Failed to save interaction log');
      return await response.json();
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

const initialFormState = {
  log_id: null,
  hcp_id: 'HCP-001',
  interaction_date: new Date().toISOString().split('T')[0],
  interaction_type: 'In-Person',
  topics_discussed: [],
  samples_dropped: '',
  sentiment: 'Positive',
  summary: '',
  status: 'Draft',
  next_steps: ''
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    hcps: [],
    selectedHcpId: 'HCP-001',
    selectedHcpProfile: null,
    formData: { ...initialFormState },
    chatMessages: [
      {
        id: 'welcome-1',
        role: 'assistant',
        content: 'Welcome to the AI-First CRM HCP Module. I am your LangGraph assistant powered by `gemma2-9b-it`. Describe your interaction, use quick prompts, or ask me to search HCP history and recommend next steps!',
        timestamp: 'Now',
        tool_calls: null
      }
    ],
    interactionHistory: [],
    followupTasks: [],
    syncHighlight: false,
    loading: false,
    error: null,
  },
  reducers: {
    setSelectedHcp: (state, action) => {
      state.selectedHcpId = action.payload;
      state.formData = { ...initialFormState, hcp_id: action.payload };
    },
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.formData[field] = value;
    },
    resetForm: (state) => {
      state.formData = { ...initialFormState, hcp_id: state.selectedHcpId };
      state.syncHighlight = false;
    },
    clearError: (state) => {
      state.error = null;
    },
    triggerSyncPulse: (state) => {
      state.syncHighlight = true;
    },
    clearSyncPulse: (state) => {
      state.syncHighlight = false;
    }
  },
  extraReducers: (builder) => {
    builder
      // fetchHcps
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.hcps = action.payload;
        if (!state.selectedHcpProfile && action.payload.length > 0) {
          const defaultHcp = action.payload.find(h => h.id === state.selectedHcpId) || action.payload[0];
          state.selectedHcpId = defaultHcp.id;
          state.selectedHcpProfile = defaultHcp;
          state.formData.hcp_id = defaultHcp.id;
        }
      })
      // fetchHcpDetails
      .addCase(fetchHcpDetails.fulfilled, (state, action) => {
        state.selectedHcpProfile = action.payload.profile;
        state.interactionHistory = action.payload.interactions;
        state.followupTasks = action.payload.followups;
      })
      // sendChatMessage
      .addCase(sendChatMessage.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        // Add user message to chat immediately for optimistic UI
        const userMsg = {
          id: `usr-${Date.now()}`,
          role: 'user',
          content: action.meta.arg.message,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        state.chatMessages.push(userMsg);
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        const { response_message, updated_form_state, tool_executions } = action.payload;
        
        // Add assistant reply with tool execution badges
        const aiMsg = {
          id: `ai-${Date.now()}`,
          role: 'assistant',
          content: response_message,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          tool_calls: tool_executions && tool_executions.length > 0 ? tool_executions : null
        };
        state.chatMessages.push(aiMsg);

        // Update form data if AI updated it
        if (updated_form_state) {
          state.formData = {
            ...state.formData,
            ...updated_form_state
          };
          state.syncHighlight = true;
        }
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to communicate with AI agent.';
        const errorMsg = {
          id: `err-${Date.now()}`,
          role: 'assistant',
          content: `⚠️ Error: ${action.payload || 'Check your Groq API key in backend/.env or server logs.'}`,
          timestamp: 'Now',
          tool_calls: null
        };
        state.chatMessages.push(errorMsg);
      })
      // submitFormInteraction
      .addCase(submitFormInteraction.fulfilled, (state, action) => {
        state.interactionHistory.unshift(action.payload);
        state.formData.status = 'Submitted';
      });
  }
});

export const {
  setSelectedHcp,
  updateFormField,
  resetForm,
  clearError,
  triggerSyncPulse,
  clearSyncPulse
} = interactionSlice.actions;

export default interactionSlice.reducer;
