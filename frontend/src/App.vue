<template>
  <div dir="rtl" lang="fa" class="min-h-screen bg-[var(--brand-sand)] text-slate-900">
    <header class="border-b border-amber-100/70 bg-white/80 backdrop-blur">
      <nav class="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-4">
        <RouterLink to="/" class="flex items-center gap-2 text-lg font-semibold text-slate-900">
          <span class="inline-flex h-10 w-10 items-center justify-center rounded-2xl bg-amber-100 text-amber-700">
            پوشاک
          </span>
          فروشگاه آوا
        </RouterLink>
        <div class="flex items-center gap-4 text-sm font-semibold text-slate-700">
          <RouterLink to="/" class="hover:text-slate-900">خانه</RouterLink>
          <RouterLink to="/cart" class="relative hover:text-slate-900">
            سبد خرید
            <span
              v-if="cart.cartCount"
              class="absolute -left-4 -top-2 flex h-5 min-w-5 items-center justify-center rounded-full bg-amber-500 px-1 text-[11px] font-semibold text-white"
            >
              {{ cart.cartCount }}
            </span>
          </RouterLink>
          <RouterLink to="/checkout" class="hover:text-slate-900">تسویه حساب</RouterLink>
          <RouterLink v-if="!cart.isAuthenticated" to="/login" class="hover:text-slate-900">ورود</RouterLink>
          <RouterLink v-if="!cart.isAuthenticated" to="/register" class="hover:text-slate-900">ثبت‌نام</RouterLink>
          <button
            v-if="cart.isAuthenticated"
            class="text-sm font-semibold text-slate-700 hover:text-slate-900"
            @click="handleLogout"
          >
            خروج
          </button>
        </div>
      </nav>
    </header>
    <main>
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { RouterLink, RouterView } from "vue-router";
import { useCartStore } from "@/stores/cart";

const cart = useCartStore();

const handleLogout = () => {
  cart.logout();
};
</script>
