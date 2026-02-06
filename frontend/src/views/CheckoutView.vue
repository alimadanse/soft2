<template>
  <section dir="rtl" lang="fa" class="min-h-screen bg-[var(--brand-sand)]">
    <div class="mx-auto w-full max-w-4xl px-6 py-10">
      <h1 class="text-2xl font-semibold text-slate-900">خلاصه پرداخت</h1>
      <div class="mt-6 grid gap-6 md:grid-cols-5">
        <div class="md:col-span-3">
          <div
            v-for="item in cart.cartItems"
            :key="item.product.id"
            class="mb-4 rounded-2xl border border-slate-200 bg-white p-4"
          >
            <div class="flex items-center justify-between">
              <div>
                <h2 class="text-base font-semibold text-slate-900">
                  {{ item.product.name }}
                </h2>
                <p class="text-xs text-slate-500">
                  سایز {{ item.variant?.size }} · رنگ {{ item.variant?.color }}
                </p>
              </div>
              <span class="text-sm font-semibold text-slate-900">
                {{ formatPrice(item.price * item.quantity) }} تومان
              </span>
            </div>
            <p class="mt-1 text-xs text-slate-500">
              تعداد: {{ item.quantity }} · {{ formatPrice(item.price) }} تومان برای هر عدد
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
        </div>
        <div class="md:col-span-2">
          <div
            v-if="successMessage"
            class="mb-4 rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700"
          >
            {{ successMessage }}
          </div>
          <div
            v-else-if="errorMessage"
            class="mb-4 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"
          >
            {{ errorMessage }}
          </div>
          <div
            v-else-if="hasStockIssues"
            class="mb-4 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"
          >
            برخی اقلام ناموجود یا با موجودی ناکافی هستند. لطفا سبد خرید را بررسی کنید.
          </div>
          <div
            v-if="!cart.isAuthenticated"
            class="mb-4 rounded-2xl border border-slate-200 bg-white p-4 text-sm text-slate-600"
          >
            <p>برای ثبت سفارش ابتدا وارد حساب شوید.</p>
            <RouterLink
              to="/login"
              class="mt-2 inline-flex text-sm font-semibold text-slate-900"
            >
              ورود به حساب
            </RouterLink>
          </div>
          <div class="rounded-2xl border border-slate-200 bg-white p-6">
            <div class="flex items-center justify-between text-sm text-slate-600">
              <span>تعداد اقلام</span>
              <span>{{ cart.cartCount }}</span>
            </div>
            <div class="mt-2 flex items-center justify-between text-sm text-slate-600">
              <span>ارسال</span>
              <span>۰ تومان</span>
            </div>
            <div class="mt-2 flex items-center justify-between text-sm text-slate-600">
              <span>مالیات</span>
              <span>۰ تومان</span>
            </div>
            <div class="mt-4 flex items-center justify-between text-lg font-semibold text-slate-900">
              <span>مجموع</span>
              <span>{{ formatPrice(cart.cartTotal) }} تومان</span>
            </div>
            <button
              class="mt-5 w-full rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-60"
              :disabled="!cart.cartItems.length || !cart.isAuthenticated || isSubmitting || hasStockIssues"
              @click="handlePlaceOrder"
            >
              ثبت سفارش
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { useCartStore } from "@/stores/cart";

const cart = useCartStore();
const router = useRouter();

const isSubmitting = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const hasStockIssues = computed(() =>
  cart.cartItems.some(
    (item) =>
      Number(item.variant?.stock) <= 0 ||
      Number(item.variant?.stock) < item.quantity
  )
);

const parseOrderError = (error) => {
  if (error?.response?.data) {
    const data = error.response.data;
    if (typeof data === "string") {
      return data;
    }
    if (data.detail) {
      return data.detail;
    }
    if (data.items) {
      return "برخی اقلام دیگر در دسترس نیستند.";
    }
  }
  return error?.message || "ثبت سفارش با مشکل مواجه شد.";
};

const handlePlaceOrder = async () => {
  errorMessage.value = "";
  successMessage.value = "";
  if (!cart.isAuthenticated) {
    router.push({ name: "login" });
    return;
  }
  if (!cart.cartItems.length) {
    errorMessage.value = "سبد خرید خالی است.";
    return;
  }
  if (hasStockIssues.value) {
    errorMessage.value = "برخی اقلام ناموجود یا با موجودی ناکافی هستند.";
    return;
  }
  isSubmitting.value = true;
  try {
    const order = await cart.placeOrder();
    successMessage.value = `سفارش شماره ${order.id} با موفقیت ثبت شد.`;
  } catch (error) {
    errorMessage.value = parseOrderError(error);
  } finally {
    isSubmitting.value = false;
  }
};

const formatPrice = (value) => {
  const price = Number(value);
  if (Number.isNaN(price)) {
    return "0.00";
  }
  return price.toFixed(2);
};
</script>
