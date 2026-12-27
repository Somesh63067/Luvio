<template>
  <PublicLayout>
    <!-- Hero Section -->
    <section id="home" class="py-5 position-relative overflow-hidden">
      <div
        class="position-absolute rounded-circle"
        style="width: 480px; height: 480px; top: -160px; right: -120px; background: radial-gradient(circle, rgba(255,77,141,0.18), transparent 70%); pointer-events: none"
      ></div>
      <div
        class="position-absolute rounded-circle"
        style="width: 420px; height: 420px; bottom: -140px; left: -120px; background: radial-gradient(circle, rgba(128,87,229,0.16), transparent 70%); pointer-events: none"
      ></div>

      <div class="container py-lg-5 position-relative">
        <div class="row align-items-center g-5">
          <div class="col-lg-6 fade-in-up">
            <span class="luvio-chip mb-3 fw-semibold" style="color: var(--luvio-pink-dark)">
              <i class="bi bi-stars"></i> Meet. Connect. Feel.
            </span>
            <h1 class="display-4 fw-bold lh-sm mb-3">
              Your Next Connection <span class="text-gradient">Starts Here.</span>
            </h1>
            <p class="lead text-muted mb-4 pe-lg-4">
              Find friends, discover your perfect match and build meaningful relationships on a modern, privacy-first platform built for adults.
            </p>
            <div class="d-flex flex-wrap gap-3 mb-4">
              <router-link to="/register" class="btn btn-luvio px-4 py-3">
                Get Started <i class="bi bi-arrow-right"></i>
              </router-link>
              <router-link to="/app/discover" class="btn btn-luvio-outline px-4 py-3">
                Explore People
              </router-link>
            </div>
            <div class="d-flex flex-wrap gap-4 small text-muted pt-2">
              <span><i class="bi bi-shield-check text-success me-1"></i> 18+ Verified Checks</span>
              <span><i class="bi bi-lock-fill text-primary me-1"></i> Private Match-Only Chat</span>
              <span><i class="bi bi-heart-fill me-1" style="color: var(--luvio-pink)"></i> Dating &amp; Friendship</span>
            </div>
          </div>

          <!-- Custom Dating-Themed Hero Illustration -->
          <div class="col-lg-6">
            <div class="position-relative mx-auto" style="max-width: 470px">
              <div class="luvio-card-elevated p-4 animate-float">
                <div class="d-flex align-items-center justify-content-between mb-3">
                  <span class="badge rounded-pill bg-luvio-gradient px-3 py-2">
                    <i class="bi bi-heart-fill me-1"></i> 92% Shared Interests
                  </span>
                  <span class="small text-muted fw-medium">Sample Preview</span>
                </div>
                <div class="row g-3 align-items-center">
                  <div class="col-6">
                    <div class="rounded-4 p-3 text-center text-white" style="background: linear-gradient(155deg, #FF4D8D, #FF8FAB)">
                      <div class="avatar-circle mx-auto mb-2 bg-white bg-opacity-25" style="width: 68px; height: 68px; font-size: 24px">MS</div>
                      <div class="fw-bold">Maya, 28</div>
                      <div class="small opacity-75">Bengaluru · Music</div>
                    </div>
                  </div>
                  <div class="col-6">
                    <div class="rounded-4 p-3 text-center text-white" style="background: linear-gradient(155deg, #8057E5, #A78BFA)">
                      <div class="avatar-circle mx-auto mb-2 bg-white bg-opacity-25" style="width: 68px; height: 68px; font-size: 24px">AM</div>
                      <div class="fw-bold">Arjun, 30</div>
                      <div class="small opacity-75">Bengaluru · Cooking</div>
                    </div>
                  </div>
                </div>
                <div class="mt-3 p-3 rounded-4 bg-luvio-soft">
                  <div class="d-flex align-items-center gap-2 small fw-semibold mb-1">
                    <i class="bi bi-chat-heart-fill" style="color: var(--luvio-pink)"></i>
                    Private Conversation Unlocked
                  </div>
                  <div class="small text-muted">
                    “Hey! Saw you love weekend hikes and indie gigs too — any favorite spot in the city?”
                  </div>
                </div>
              </div>

              <!-- Floating pill -->
              <div
                class="position-absolute bg-white rounded-pill shadow px-3 py-2 d-flex align-items-center gap-2 small fw-semibold"
                style="bottom: -16px; left: -10px; border: 1px solid var(--luvio-border)"
              >
                <i class="bi bi-patch-check-fill text-primary fs-5"></i>
                Safe &amp; Moderated Community
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- How Luvio Works -->
    <section id="how-it-works" class="py-5">
      <div class="container py-4">
        <div class="text-center mb-5">
          <span class="luvio-chip mb-2 fw-semibold" style="color: var(--luvio-purple)">How It Works</span>
          <h2 class="fw-bold">Three Simple Steps to Real Connection</h2>
        </div>
        <div class="row g-4">
          <div v-for="(step, idx) in steps" :key="step.title" class="col-md-4">
            <div class="luvio-card p-4 h-100">
              <div
                class="rounded-4 d-inline-flex align-items-center justify-content-center text-white mb-3 bg-luvio-gradient"
                style="width: 52px; height: 52px"
              >
                <i :class="step.icon" class="fs-4"></i>
              </div>
              <div class="small fw-bold text-uppercase mb-1" style="color: var(--luvio-pink)">Step {{ idx + 1 }}</div>
              <h5 class="fw-bold mb-2">{{ step.title }}</h5>
              <p class="text-muted small mb-0">{{ step.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Discover New People & Friendship/Dating Features -->
    <section id="discover" class="py-5 bg-white">
      <div class="container py-4">
        <div class="row align-items-center g-5">
          <div class="col-lg-5">
            <span class="luvio-chip mb-2 fw-semibold" style="color: var(--luvio-pink-dark)">Friendship &amp; Dating</span>
            <h2 class="fw-bold mb-3">One Space for Every Kind of Meaningful Bond</h2>
            <p class="text-muted mb-4">
              Whether you are looking for genuine friendships in a new city, a casual spark, or a serious long-term relationship, Luvio matches you with people who share your goals.
            </p>
            <div class="d-flex flex-column gap-3">
              <div v-for="feat in discoverFeatures" :key="feat.title" class="d-flex gap-3">
                <div class="rounded-3 bg-luvio-soft d-flex align-items-center justify-content-center flex-shrink-0" style="width: 44px; height: 44px">
                  <i :class="feat.icon" class="fs-5" style="color: var(--luvio-purple)"></i>
                </div>
                <div>
                  <h6 class="fw-bold mb-1">{{ feat.title }}</h6>
                  <p class="text-muted small mb-0">{{ feat.desc }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="col-lg-7">
            <div class="row g-3">
              <div v-for="card in sampleCards" :key="card.name" class="col-sm-6">
                <div class="luvio-card p-4 h-100">
                  <div class="d-flex align-items-center gap-3 mb-3">
                    <UserAvatar :name="card.name" :seed="card.name" :size="52" :online="card.online" />
                    <div>
                      <div class="fw-bold d-flex align-items-center gap-1">
                        {{ card.name }}, {{ card.age }}
                        <i v-if="card.verified" class="bi bi-patch-check-fill badge-verified"></i>
                      </div>
                      <div class="small text-muted">{{ card.city }} · {{ card.goal }}</div>
                    </div>
                  </div>
                  <p class="small text-muted mb-3">{{ card.bio }}</p>
                  <div class="d-flex flex-wrap gap-1">
                    <span v-for="tag in card.tags" :key="tag" class="luvio-chip py-1 px-2" style="font-size: 0.74rem">
                      {{ tag }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
            <div class="text-end mt-2 small text-muted fst-italic">
              Illustrative sample profiles. Create a free account to discover real members.
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Why Choose Luvio + Safety & Privacy -->
    <section id="safety" class="py-5">
      <div class="container py-4">
        <div class="text-center mb-5">
          <span class="luvio-chip mb-2 fw-semibold text-success">
            <i class="bi bi-shield-fill-check"></i> Safety &amp; Privacy First
          </span>
          <h2 class="fw-bold">Why Choose Luvio</h2>
          <p class="text-muted mx-auto" style="max-width: 620px">
            We build trust into every database rule, upload check, and moderation workflow.
          </p>
        </div>
        <div class="row g-4">
          <div v-for="item in safetyItems" :key="item.title" class="col-md-6 col-lg-3">
            <div class="luvio-card p-4 h-100 text-center">
              <div class="rounded-circle bg-luvio-soft mx-auto mb-3 d-flex align-items-center justify-content-center" style="width: 58px; height: 58px">
                <i :class="item.icon" class="fs-3 text-gradient"></i>
              </div>
              <h6 class="fw-bold mb-2">{{ item.title }}</h6>
              <p class="small text-muted mb-0">{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Sample Testimonials -->
    <section id="about" class="py-5 bg-white">
      <div class="container py-4">
        <div class="text-center mb-5">
          <span class="badge rounded-pill bg-warning text-dark px-3 py-2 mb-2">
            Sample Content — Placeholder Until Genuine Member Reviews Exist
          </span>
          <h2 class="fw-bold">Designed for Real Stories</h2>
        </div>
        <div class="row g-4">
          <div v-for="t in sampleTestimonials" :key="t.author" class="col-md-4">
            <div class="luvio-card p-4 h-100 d-flex flex-column">
              <div class="small text-muted mb-2 fw-semibold">[Sample Testimonial]</div>
              <p class="fst-italic flex-grow-1">“{{ t.quote }}”</p>
              <div class="d-flex align-items-center gap-2 mt-3">
                <UserAvatar :name="t.author" :seed="t.author" :size="38" />
                <div>
                  <div class="fw-bold small">{{ t.author }}</div>
                  <div class="text-muted" style="font-size: 0.76rem">{{ t.meta }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- FAQ -->
    <section class="py-5">
      <div class="container py-4" style="max-width: 820px">
        <div class="text-center mb-4">
          <h2 class="fw-bold">Frequently Asked Questions</h2>
        </div>
        <div class="d-flex flex-column gap-3">
          <div
            v-for="(faq, i) in faqs"
            :key="faq.q"
            class="luvio-card overflow-hidden"
          >
            <button
              class="btn w-100 text-start p-3 p-md-4 d-flex justify-content-between align-items-center fw-semibold border-0"
              @click="openFaq = openFaq === i ? -1 : i"
            >
              <span>{{ faq.q }}</span>
              <i :class="openFaq === i ? 'bi bi-chevron-up' : 'bi bi-chevron-down'" class="text-muted"></i>
            </button>
            <div v-if="openFaq === i" class="px-3 px-md-4 pb-4 text-muted small">
              {{ faq.a }}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Final CTA -->
    <section class="py-5">
      <div class="container">
        <div class="rounded-5 p-5 text-center text-white bg-luvio-gradient shadow-lg">
          <h2 class="fw-bold text-white mb-2">Ready to Meet Someone Genuine?</h2>
          <p class="opacity-90 mb-4">Join Luvio today. It is free to create your profile and start exploring.</p>
          <router-link to="/register" class="btn bg-white text-dark fw-bold rounded-pill px-5 py-3">
            Join Luvio Free
          </router-link>
        </div>
      </div>
    </section>
  </PublicLayout>
</template>

<script setup>
import { ref } from 'vue'
import UserAvatar from '@/components/UserAvatar.vue'
import PublicLayout from '@/layouts/PublicLayout.vue'

const openFaq = ref(0)

const steps = [
  {
    icon: 'bi bi-person-heart',
    title: 'Build Your Profile',
    desc: 'Share your interests, connection goals, and photos through our guided 5-step onboarding.',
  },
  {
    icon: 'bi bi-compass',
    title: 'Discover Compatible People',
    desc: 'Browse, filter by age, city, and shared passions, and like the people who resonate with you.',
  },
  {
    icon: 'bi bi-chat-heart',
    title: 'Match & Chat Privately',
    desc: 'When the feeling is mutual, real-time messaging and WebRTC audio/video calling unlock right away.',
  },
]

const discoverFeatures = [
  {
    icon: 'bi bi-sliders2',
    title: 'Smart Compatibility Filtering',
    desc: 'Matches respect both users’ age ranges, preferred genders, connection goals, and shared interests.',
  },
  {
    icon: 'bi bi-lightning-charge',
    title: 'Real-Time Messaging',
    desc: 'Enjoy instant chat, emojis, image & video attachments, replies, typing indicators, and read receipts.',
  },
  {
    icon: 'bi bi-camera-video',
    title: 'Audio & Video Calls',
    desc: 'One-to-one WebRTC calling directly inside your matched conversation with configurable TURN support.',
  },
]

const sampleCards = [
  {
    name: 'Maya',
    age: 28,
    city: 'Bengaluru',
    goal: 'Serious Relationship',
    bio: 'Product designer who loves indie gigs, chai spots, and weekend hikes.',
    tags: ['Music', 'Travel', 'Photography'],
    verified: true,
    online: true,
  },
  {
    name: 'Sam',
    age: 28,
    city: 'Pune',
    goal: 'Friendship',
    bio: 'Indie game dev and trivia fan looking for authentic new friends.',
    tags: ['Gaming', 'Technology', 'Art'],
    verified: false,
    online: false,
  },
]

const safetyItems = [
  {
    icon: 'bi bi-person-check',
    title: '18+ Only Platform',
    desc: 'Age is validated server-side from date of birth at registration and enforced in PostgreSQL.',
  },
  {
    icon: 'bi bi-eye-slash',
    title: 'Privacy Controls',
    desc: 'Control profile visibility, online indicator, last seen, and never expose exact addresses.',
  },
  {
    icon: 'bi bi-shield-exclamation',
    title: 'Block & Report Tools',
    desc: 'Instantly block users or report profiles, messages, and photos directly to moderation.',
  },
  {
    icon: 'bi bi-database-lock',
    title: 'Row Level Security',
    desc: 'Private conversations and media are strictly restricted to authorized match participants.',
  },
]

const sampleTestimonials = [
  {
    quote: 'Having friendship and dating goals clearly labeled saved me so much awkward guessing.',
    author: 'Sample Reader A',
    meta: 'Illustrative placeholder review',
  },
  {
    quote: 'I appreciate that nobody can message me unless we both genuinely matched first.',
    author: 'Sample Reader B',
    meta: 'Illustrative placeholder review',
  },
  {
    quote: 'Clean design, quick onboarding, and simple safety controls when you need them.',
    author: 'Sample Reader C',
    meta: 'Illustrative placeholder review',
  },
]

const faqs = [
  {
    q: 'Is Luvio free to use?',
    a: 'Yes. Creating a profile, discovering people, mutual matching, and real-time chat are available on the Free tier. Optional Luvio Plus and Premium tiers remain strictly in test mode until a real payment provider is configured.',
  },
  {
    q: 'Who can message me on Luvio?',
    a: 'Only active mutual matches can send you messages. Blocking a user immediately removes visibility and disables messaging between both accounts.',
  },
  {
    q: 'Are audio and video calls ready across all networks?',
    a: 'Luvio includes WebRTC audio/video calling with signaling and STUN support. For reliable calls across separate networks and strict firewalls, configure a TURN server as documented in docs/DEPLOYMENT.md and test between two separate devices.',
  },
  {
    q: 'Can anyone join if they are under 18?',
    a: 'No. Luvio is strictly for adults 18 and older, enforced on both the backend API and PostgreSQL schema constraints.',
  },
]
</script>
