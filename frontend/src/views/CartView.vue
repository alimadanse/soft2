<template>
  <section dir="rtl" lang="fa" class="min-h-screen bg-[var(--brand-sand)]">
    <div class="mx-auto w-full max-w-4xl px-6 py-10">
      <h1 class="text-2xl font-semibold text-slate-900">سبد خرید شما</h1>
      <div v-if="cart.cartItems.length" class="mt-6 grid gap-6">
        <div
          v-for="item in cart.cartItems"
          :key="item.product.id"
          class="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white/80 p-4 shadow-sm sm:flex-row sm:items-center sm:justify-between"
        >
          <div>
            <h2 class="text-lg font-semibold text-slate-900">
              {{ item.product.name }}
            </h2>
            <p class="text-sm text-slate-500">
              سایز {{ item.variant?.size }} · رنگ {{ item.variant?.color }}
            </p>
            <p class="mt-1 text-sm font-semibold text-slate-900">
              {{ formatPrice(item.price) }} تومان
            </p>
            <p v-if="Number(item.variant?.stock) <= 0" class="mt-2 text-xs font-semibold text-rose-600">
              ناموجود
            </p>
            <p
              v-else-if="Number(item.variant?.stock) < item.quantity"
              class="mt-2 text-xs font-semibold text-rose-600"
            >
              موجودی کافی نیست
            </p>
          </div>
          <div class="flex items-center gap-3">
            <input
              v-model.number="item.quantity"
              type="number"
              min="1"
              :max="item.variant?.stock || undefined"
              class="w-20 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700"
              @change="cart.updateQuantity(item.product.id, item.variant?.id, item.quantity)"
            />
            <button
              class="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold uppercase text-slate-600 transition hover:border-slate-400"
              @click="cart.removeFromCart(item.product.id, item.variant?.id)"
            >
              حذف
            </button>
          </div>
        </div>

        <div
          v-if="hasStockIssues"
          class="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"
        >
          بعضی از کالاها ناموجود یا با موجودی ناکافی هستند. قبل از پرداخت موجودی را بررسی کنید.
        </div>

        <div class="rounded-2xl border border-slate-200 bg-white p-6">
          <div class="flex items-center justify-between text-sm text-slate-600">
            <span>تعداد اقلام</span>
            <span>{{ cart.cartCount }}</span>
          </div>
          <div class="mt-2 flex items-center justify-between text-lg font-semibold text-slate-900">
            <span>مجموع</span>
            <span>{{ formatPrice(cart.cartTotal) }} تومان</span>
          </div>
          <RouterLink
            to="/checkout"
            class="mt-4 inline-flex w-full items-center justify-center rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800"
          >
            ادامه برای پرداخت
          </RouterLink>
        </div>
      </div>
      <div v-else class="mt-6 text-sm text-slate-500">
        سبد خرید شما خالی است. از بین محصولات موجود انتخاب کنید و خرید را شروع کنید.
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from "vue";
import { RouterLink } from "vue-router";
import { useCartStore } from "@/stores/cart";

const cart = useCartStore();

const hasStockIssues = computed(() =>
  cart.cartItems.some(
    (item) =>
      Number(item.variant?.stock) <= 0 ||
      Number(item.variant?.stock) < item.quantity
  )
);

const formatPrice = (value) => {
  const price = Number(value);
  if (Number.isNaN(price)) {
    return "0.00";
  }
  return price.toFixed(2);
};
</script>
