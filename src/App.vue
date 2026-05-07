<script setup>
import { onMounted } from 'vue'
import { usePageData } from './useData.js'

const { pageData, loading, error, expandedYears, fetchData, toggleYear } = usePageData()

onMounted(fetchData)
</script>

<template>
  <div id="app">
    <div v-if="loading" class="status-block">加载中...</div>
    <div v-else-if="error" class="status-block">加载失败，请刷新重试。</div>
    <div v-else>
      <div class="container">
        <nav class="navbar navbar-light navbar-expand-lg">
          <div class="navbar-brand">{{ pageData.profile.name }}</div>
          <div class="navbar-links">
            <a v-for="item in pageData.navLinks" :key="item.id" :href="item.href" class="nav-link">{{ item.label }}</a>
          </div>
        </nav>
      </div>

      <div class="main-container">
        <div class="profile-section">
          <div class="photo-column">
            <div class="avatar-container">
              <img :src="pageData.profile.avatar" alt="avatar" class="avatar-image" />
            </div>
            <div class="contact-info">
              <a v-for="contact in pageData.contacts" :key="contact.type" :href="contact.href" class="contact-link">
                <span :class="['icon', contact.iconClass]"></span>
                {{ contact.label }}
              </a>
            </div>
          </div>

          <div class="intro-column">
            <div class="intro-card">
              <p
                class="intro-text"
                v-for="(paragraph, index) in pageData.profile.introParagraphs"
                :key="index"
                v-html="paragraph"
              ></p>
              <p class="intro-text">
                <span class="label">标签：</span>
                <span v-for="(tag, index) in pageData.profile.tags" :key="tag">
                  {{ tag }}<span v-if="index + 1 < pageData.profile.tags.length">、</span>
                </span>
              </p>
            </div>
          </div>
        </div>

        <section class="section" id="news">
          <div class="section-header">最新动态</div>
          <div class="section-content">
            <div class="list-group">
              <div class="list-group-item" v-for="item in pageData.news" :key="item.id">
                <strong>{{ item.date }}</strong>: <span>{{ item.text }}</span>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="publications">
          <div class="section-header">科研经历</div>
          <div v-for="section in pageData.projects.sections" :key="section.id" class="year-section">
            <div class="year-header" :data-year="section.year" @click="toggleYear(section.id)">
              <span :class="['expand-icon', { collapsed: !expandedYears[section.id] }]">▾</span>
              <span>{{ section.year }}</span>
            </div>
            <div :class="['year-content', { collapsed: !expandedYears[section.id] }]">
              <div class="research-card" v-for="research in section.items" :key="research.id">
                <div class="research-image-container">
                  <img :src="research.image" :alt="research.alt" class="research-image" />
                </div>
                <div class="research-content">
                  <p class="research-title">{{ research.title }}</p>
                  <p class="research-desc">{{ research.desc }}</p>
                  <p v-if="research.award" class="research-award">{{ research.award }}</p>
                  <p v-if="research.status" class="research-status">{{ research.status }}</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="awards">
          <div class="section-header">获奖与荣誉</div>
          <div class="section-content">
            <div class="list-group">
              <div class="list-group-item" v-for="award in pageData.awards" :key="award.id">
                <div class="row">
                  <div class="col-3">{{ award.year }}</div>
                  <div class="col-9">
                    <p class="award-text">{{ award.text }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="experience">
          <div class="section-header">个人经历</div>
          <div class="section-content">
            <div class="list-group">
              <div class="list-group-item" v-for="exp in pageData.experiences" :key="exp.id">
                <div class="row">
                  <div class="col-3">{{ exp.period }}</div>
                  <div class="col-9">
                    <p class="exp-title">{{ exp.title }}</p>
                    <p v-if="exp.description" class="exp-desc">{{ exp.description }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="student-work">
          <div class="section-header">学生工作经历</div>
          <div class="section-content">
            <div class="list-group">
              <div class="list-group-item" v-for="item in pageData.studentWork" :key="item.id">
                <div class="row">
                  <div class="col-3">{{ item.period }}</div>
                  <div class="col-9">
                    <p v-for="title in item.titles" :key="title" class="exp-title">{{ title }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="books">
          <div class="section-header" id="book">阅读书单</div>
          <div class="section-content">
            <div class="list-group">
              <div class="list-group-item" v-for="book in pageData.books" :key="book.id" style="text-align: left; padding: 0.5vw 5vw;">
                <div class="research-card">
                  <div class="research-image-container">
                    <img :src="book.image" :alt="book.title" class="research-image" />
                  </div>
                  <div class="research-content">
                    <p class="research-title">{{ book.title }}</p>
                    <p class="research-desc">{{ book.author }}</p>
                    <p class="research-summary">{{ book.summary }}</p>
                    <p class="research-status">{{ book.date }}</p>
                    <a :href="book.link" class="book-link" target="_blank" rel="noreferrer">京东购买</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="game">
          <div class="section-header">终极塔防</div>
          <div class="section-content">
            <div class="game-container" style="width: 100%; height: 650px; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
              <iframe :src="pageData.game.iframeSrc" style="width: 100%; height: 100%; border: none; border-radius: 12px;" title="终极塔防游戏"></iframe>
            </div>
          </div>
        </section>

        <div class="back-to-top">
          <a href="#" class="top-link">返回顶部</a>
        </div>
      </div>

      <div class="footer">
        <p class="footer-text">{{ pageData.footerText }}</p>
      </div>
    </div>
  </div>
</template>
