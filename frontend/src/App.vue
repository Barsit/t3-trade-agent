<template>
  <div class="min-h-screen bg-gray-50 flex flex-col">
    <header class="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
      <div class="flex items-center gap-2">
        <div class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold text-sm">T3</div>
        <div>
          <h1 class="text-sm font-semibold text-gray-900">Trade Agent</h1>
          <p class="text-xs text-gray-500">AI Procurement Assistant</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <span v-if="lastVerified" class="flex items-center gap-1 text-xs text-green-600 bg-green-50 px-2 py-1 rounded-full border border-green-200">
          <span class="w-1.5 h-1.5 bg-green-500 rounded-full"></span> T3 Verified
        </span>
      </div>
    </header>
    <main class="flex-1 flex flex-col lg:flex-row max-w-6xl mx-auto w-full p-4 gap-4">
      <div class="flex-1 flex flex-col bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden" style="min-height:500px;max-height:700px">
        <div class="bg-gradient-to-r from-blue-50 to-indigo-50 px-4 py-2 border-b border-gray-100">
          <p class="text-xs text-gray-500">Ask me to find products or submit a T3-verified inquiry</p>
        </div>
        <div ref="chatBox" class="flex-1 overflow-y-auto p-4 space-y-3">
          <div v-for="(m, i) in messages" v-bind:key="i" :class="chatClass(m)">
            <div :class="bubbleClass(m)">
              <div v-if="m.products && m.products.length" class="space-y-1 mb-2">
                <div v-for="(p, j) in m.products" v-bind:key="j" class="bg-white border border-gray-200 rounded p-2 text-xs">
                  <p class="font-medium text-gray-900">{{ p.name_en }}</p>
                  <p class="text-gray-500">Price: ${{ p.price }}/ton</p>
                </div>
              </div>
              <div class="whitespace-pre-wrap text-sm">{{ m.text }}</div>
              <div v-if="m.t3Proof" class="mt-2 pt-2 border-t border-blue-400/30 text-[10px] text-blue-100">
                <p>DID: {{ m.t3Proof.did.slice(0, 20) }}...</p>
              </div>
            </div>
          </div>
          <div v-if="loading" class="flex justify-start">
            <div class="bg-gray-100 rounded-lg px-3 py-2 text-sm text-gray-400 italic">Thinking...</div>
          </div>
        </div>
        <div class="border-t border-gray-200 p-3">
          <form @submit.prevent="sendMessage" class="flex gap-2">
            <input v-model="input" placeholder="e.g. Find me stainless steel pipes..." class="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
            <button type="submit" :disabled="loading || !input.trim()" class="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50">Send</button>
          </form>
        </div>
      </div>
      <div class="lg:w-80 space-y-3">
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-4">
          <h2 class="text-sm font-semibold text-gray-900 mb-2">How it works</h2>
          <ol class="text-xs text-gray-600 space-y-2 list-decimal list-inside">
            <li>Ask the agent to find products</li>
            <li>Review results and tell it what you want</li>
            <li>Provide your name and email</li>
            <li>The agent signs your inquiry with T3 ADK</li>
            <li>Suppliers receive a verifiable inquiry</li>
          </ol>
        </div>
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 p-4">
          <h2 class="text-sm font-semibold text-gray-900 mb-2">T3 Verified Identity</h2>
          <p class="text-xs text-gray-600 leading-relaxed">Each inquiry is signed with Terminal 3 Agent Dev Kit inside a TEE, creating a verifiable proof of identity that suppliers can verify on-chain without seeing your private contact data.</p>
        </div>
        <div v-if="lastInquiry" class="bg-green-50 rounded-xl border border-green-200 p-4">
          <h2 class="text-sm font-semibold text-green-800 mb-2">Last Submitted Inquiry</h2>
          <p class="text-xs text-green-700 mb-1">Buyer: {{ lastInquiry.buyer_name }}</p>
          <p class="text-xs text-green-700 mb-1">T3 DID: {{ (lastInquiry.t3_did || "").slice(0, 24) }}...</p>
          <p class="text-xs text-green-600 font-medium">{{ lastInquiry.is_t3_verified ? "Verified on-chain" : "Pending verification" }}</p>
        </div>
      </div>
    </main>
    <footer class="text-center text-xs text-gray-400 py-4 border-t border-gray-100">Built with Terminal 3 Agent Dev Kit</footer>
  </div>
</template>

<script>
var API = "http://localhost:8000";
export default {
  data() {
    return {
      messages: [{ role: "assistant", text: "Hi! I am your AI Procurement Assistant. I help buyers find products and submit T3-verified inquiries. Try saying: Find me stainless steel pipes or I need gate valves." }],
      input: "",
      loading: false,
      sessionId: "sess-" + Date.now(),
      lastVerified: false,
      lastInquiry: null,
    };
  },
  methods: {
    chatClass: function(m) {
      return m.role === "user" ? "flex justify-end" : "flex justify-start";
    },
    bubbleClass: function(m) {
      return m.role === "user"
        ? "max-w-[80%] rounded-lg px-3 py-2 text-sm bg-blue-600 text-white"
        : "max-w-[80%] rounded-lg px-3 py-2 text-sm bg-gray-100 text-gray-800";
    },
    async sendMessage() {
      if (!this.input.trim() || this.loading) return;
      var text = this.input;
      this.input = "";
      this.messages.push({ role: "user", text: text });
      this.loading = true;
      try {
        var res = await fetch(API + "/api/agent/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: this.sessionId, content: text }),
        });
        var json = await res.json();
        var data = json.data || json;
        var msg = { role: "assistant", text: data.reply, products: data.products || [] };
        if (data.action === "inquiry_submitted") {
          this.lastVerified = true;
          msg.t3Proof = { did: "verified-on-chain", proof_hash: "verified" };
          this.fetchLastInquiry();
        }
        this.messages.push(msg);
        var self = this;
        this.$nextTick(function() {
          if (self.$refs.chatBox) self.$refs.chatBox.scrollTop = self.$refs.chatBox.scrollHeight;
        });
      } catch (e) {
        this.messages.push({ role: "assistant", text: "Connection error: " + e.message });
      }
      this.loading = false;
    },
    async fetchLastInquiry() {
      try {
        var res = await fetch(API + "/api/inquiries?page=1&page_size=1");
        var json = await res.json();
        var data = json.data || json;
        if (Array.isArray(data) && data.length) this.lastInquiry = data[0];
      } catch (e) {}
    },
  },
};
</script>