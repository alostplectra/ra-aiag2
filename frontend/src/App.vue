<template>
  <div class="page">
    <header class="header">
      <h1>Analista de Aseguramiento de Ingresos</h1>
      <p>Consulta la base de conocimiento oficial. Preguntas fuera de alcance seran rechazadas.</p>
    </header>

    <main class="chat-container">
      <section ref="chatBody" class="conversation">
        <div
          v-for="(message, index) in messages"
          :key="index"
          :class="['bubble', message.role]"
        >
          <span class="label">{{ message.role === "user" ? "Tu" : "Agente" }}</span>
          <p>{{ message.content }}</p>
        </div>
        <div v-if="loading" class="bubble assistant pending">
          <span class="label">Agente</span>
          <p>Analizando informacion autorizada...</p>
        </div>
      </section>

      <section v-if="sources.length" class="sources">
        <h2>Fragmentos consultados</h2>
        <article
          v-for="(item, idx) in sources"
          :key="idx"
          class="source-card"
        >
          <strong v-if="item.title">{{ item.title }}</strong>
          <p>{{ item.content }}</p>
        </article>
      </section>
    </main>

    <form class="composer" @submit.prevent="handleSend">
      <textarea
        v-model="draft"
        :disabled="loading"
        placeholder="Escribe tu consulta basada en la tabla autorizada..."
      ></textarea>
      <button type="submit" :disabled="loading || !draft.trim()">
        {{ loading ? "Enviando..." : "Enviar" }}
      </button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, reactive, ref, watch } from "vue";
import type { ChatMessage, SourceChunk } from "./api/chat";
import { sendChat } from "./api/chat";

const state = reactive({
  messages: [] as ChatMessage[],
  sources: [] as SourceChunk[],
  error: "",
  loading: false,
});

const draft = ref("");
const chatBody = ref<HTMLElement | null>(null);

const messages = computed(() => state.messages);
const sources = computed(() => state.sources);
const loading = computed(() => state.loading);
const error = computed(() => state.error);

watch(messages, async () => {
  await nextTick();
  if (chatBody.value) {
    chatBody.value.scrollTop = chatBody.value.scrollHeight;
  }
});

async function handleSend() {
  const content = draft.value.trim();
  if (!content || state.loading) {
    return;
  }

  state.error = "";
  state.loading = true;

  state.messages.push({ role: "user", content });
  draft.value = "";

  try {
    const response = await sendChat(content, state.messages.slice(-10));
    state.messages.push({ role: "assistant", content: response.answer });
    state.sources = response.source_chunks;
  } catch (err) {
    console.error(err);
    state.error = "No se pudo obtener la respuesta. Intenta nuevamente.";
  } finally {
    state.loading = false;
  }
}
</script>

<style scoped>
.page {
  margin: 0 auto;
  padding: 1.5rem;
  max-width: 960px;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-height: 100vh;
}

.header {
  background: white;
  padding: 1.5rem;
  border-radius: 0.75rem;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
}

.header h1 {
  margin: 0 0 0.5rem;
  font-size: 1.6rem;
}

.chat-container {
  display: grid;
  grid-template-columns: 3fr 2fr;
  gap: 1rem;
}

.conversation {
  background: white;
  border-radius: 0.75rem;
  padding: 1.25rem;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
  max-height: 60vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.bubble {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  background: #eef2ff;
}

.bubble.user {
  align-self: flex-end;
  background: #2563eb;
  color: white;
}

.bubble.assistant {
  align-self: flex-start;
}

.bubble.pending {
  opacity: 0.7;
  font-style: italic;
}

.label {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-weight: 600;
}

.sources {
  background: white;
  border-radius: 0.75rem;
  padding: 1.25rem;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
  overflow-y: auto;
  max-height: 60vh;
}

.sources h2 {
  margin-top: 0;
  font-size: 1.1rem;
}

.source-card {
  border: 1px solid #dbeafe;
  border-radius: 0.5rem;
  padding: 0.75rem;
  margin-bottom: 0.75rem;
  background: #f8fafc;
}

.composer {
  display: flex;
  gap: 1rem;
}

.composer textarea {
  flex: 1;
  min-height: 80px;
  resize: vertical;
  padding: 0.75rem;
  border-radius: 0.75rem;
  border: 1px solid #cbd5f5;
  font-size: 1rem;
}

.composer button {
  min-width: 120px;
  border: none;
  border-radius: 0.75rem;
  background: #2563eb;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.composer button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error {
  color: #b91c1c;
  margin: 0;
}

@media (max-width: 960px) {
  .chat-container {
    grid-template-columns: 1fr;
  }

  .conversation,
  .sources {
    max-height: none;
  }
}
</style>
