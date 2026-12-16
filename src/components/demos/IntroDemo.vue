<script setup lang="ts">
import { BookOpen, ExternalLink, PlayCircle, Sparkles, Youtube } from 'lucide-vue-next'
import UiCard from '@/components/ui/UiCard.vue'
import UiBadge from '@/components/ui/UiBadge.vue'

const videos = [
  {
    chapter: 'Відео 1',
    title: 'But what is a neural network?',
    desc: 'Що таке нейрони, шари, ваги та зсуви на прикладі розпізнавання рукописних цифр (MNIST).',
    url: 'https://www.youtube.com/watch?v=aircAruvnKk',
  },
  {
    chapter: 'Відео 2',
    title: 'Gradient descent, how neural networks learn',
    desc: 'Функція втрат (Loss), ландшафт екстремумів та як градієнтний спуск навчає мережу.',
    url: 'https://www.youtube.com/watch?v=IHZwWFHWa-w',
  },
  {
    chapter: 'Відео 3',
    title: 'What is backpropagation really doing?',
    desc: 'Інтуїтивне пояснення зворотного поширення помилки та руху кроків від виходу до входу.',
    url: 'https://www.youtube.com/watch?v=Ilg3gGewQ5U',
  },
  {
    chapter: 'Відео 4',
    title: 'Backpropagation calculus',
    desc: 'Точна математика Chain Rule, частинні похідні та формули матаналізу за лаштунками навчання.',
    url: 'https://www.youtube.com/watch?v=tIeHLnjs5U8',
  },
]
</script>

<template>
  <div class="space-y-5">
    <!-- Greeting & Live Links -->
    <UiCard class="p-6 space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <UiBadge variant="success" class="gap-1.5">
          <Sparkles class="h-3.5 w-3.5" />
          Вступ · Матаналіз у нейронних мережах
        </UiBadge>
      </div>

      <div class="space-y-3">
        <h2 class="text-2xl sm:text-3xl font-bold tracking-tight text-zinc-100">
          Всім привіт! 👋
        </h2>
        <p class="text-sm sm:text-base text-zinc-200 leading-relaxed">
          Я згенерував цей сайт для демонстрації роботи нейронних мереж і перетворив його на лекцію.
        </p>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Якщо вам цікава ця тема — дуже рекомендую відео <strong>3Blue1Brown</strong> (Grant Sanderson), які найкраще у світі візуалізують математику нейронних мереж.
        </p>
      </div>

      <!-- Links to both GitHub Pages builds -->
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 pt-1">
        <a
          href="https://levkz.github.io/neural-networks-interactive-demo/"
          target="_blank"
          rel="noopener noreferrer"
          class="group rounded-xl border border-emerald-500/40 bg-emerald-500/10 p-4 transition-colors hover:bg-emerald-500/15"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">
              Інтерактивне демо
            </span>
            <ExternalLink class="h-4 w-4 text-emerald-400 transition-transform group-hover:translate-x-0.5" />
          </div>
          <div class="mt-1 font-mono text-xs text-zinc-200 break-all">
            https://levkz.github.io/neural-networks-interactive-demo/
          </div>
        </a>

        <a
          href="https://levkz.github.io/neural-networks-interactive-demo/lecture/"
          target="_blank"
          rel="noopener noreferrer"
          class="group rounded-xl border border-sky-500/40 bg-sky-500/10 p-4 transition-colors hover:bg-sky-500/15"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="text-xs font-semibold uppercase tracking-wider text-sky-300">
              Інтерактивна лекція
            </span>
            <ExternalLink class="h-4 w-4 text-sky-300 transition-transform group-hover:translate-x-0.5" />
          </div>
          <div class="mt-1 font-mono text-xs text-zinc-200 break-all">
            https://levkz.github.io/neural-networks-interactive-demo/lecture/
          </div>
        </a>
      </div>
    </UiCard>

    <!-- 3Blue1Brown Videos Card -->
    <UiCard class="p-6 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-2.5">
          <div class="flex h-9 w-9 items-center justify-center rounded-lg border border-red-500/40 bg-red-500/15 text-red-400">
            <Youtube class="h-5 w-5" />
          </div>
          <div>
            <h3 class="text-base font-semibold text-zinc-100">
              Відео 3Blue1Brown про нейронні мережі (Deep Learning)
            </h3>
            <p class="text-xs text-zinc-400">
              Чотири ключові епізоди, на ідеях яких побудовані ці інтерактивні демонстрації
            </p>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <a
            href="https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex items-center gap-1.5 rounded-lg border border-red-500/40 bg-red-500/15 px-3 py-1.5 text-xs font-medium text-red-200 hover:bg-red-500/25 transition-colors"
          >
            <PlayCircle class="h-3.5 w-3.5" />
            Повний плейлист YouTube
          </a>
          <a
            href="https://www.3blue1brown.com/topics/neural-networks"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex items-center gap-1.5 rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-200 hover:bg-zinc-800 transition-colors"
          >
            <BookOpen class="h-3.5 w-3.5 text-sky-400" />
            Веб-уроки 3Blue1Brown
          </a>
        </div>
      </div>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-2">
        <a
          v-for="v in videos"
          :key="v.url"
          :href="v.url"
          target="_blank"
          rel="noopener noreferrer"
          class="group rounded-xl border border-zinc-800 bg-zinc-950/70 p-4 space-y-1.5 transition-colors hover:border-zinc-600 hover:bg-zinc-900/70"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="font-mono text-[11px] font-semibold uppercase tracking-wider text-red-400">
              {{ v.chapter }}
            </span>
            <ExternalLink class="h-3.5 w-3.5 text-zinc-500 group-hover:text-zinc-200" />
          </div>
          <div class="text-sm font-semibold text-zinc-100 group-hover:text-emerald-300 transition-colors">
            {{ v.title }}
          </div>
          <p class="text-xs text-zinc-400 leading-relaxed">
            {{ v.desc }}
          </p>
        </a>
      </div>
    </UiCard>

    <!-- How to navigate -->
    <UiCard class="p-5 bg-zinc-950/60">
      <h3 class="text-sm font-semibold text-zinc-200 mb-2">Як користуватися цим демо</h3>
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-3 text-xs text-zinc-400">
        <div class="rounded-lg border border-zinc-800/80 bg-zinc-900/40 p-3">
          <strong class="text-zinc-200 block mb-0.5">1. Навігація</strong>
          Використовуйте згортувану бічну панель зліва або кнопки «Попередня / Наступна» внизу кожної сторінки.
        </div>
        <div class="rounded-lg border border-zinc-800/80 bg-zinc-900/40 p-3">
          <strong class="text-zinc-200 block mb-0.5">2. Редагування на графі</strong>
          У мережах додавання, множення та 9-літерного детектора ваги та зсуви <span class="font-mono">b</span> можна змінювати прямо на графі.
        </div>
        <div class="rounded-lg border border-zinc-800/80 bg-zinc-900/40 p-3">
          <strong class="text-zinc-200 block mb-0.5">3. Кольори мережі</strong>
          Ваги: <span class="text-red-400">червоні (&lt;0)</span>, чорні (0), <span class="text-emerald-400">зелені (&gt;0)</span>. Активації нейронів: від чорної до білої з білим контуром.
        </div>
      </div>
    </UiCard>
  </div>
</template>
