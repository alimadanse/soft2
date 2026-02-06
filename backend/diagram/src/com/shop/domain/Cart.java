package com.shop.domain;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

public class Cart {
    private User user;
    private List items = new ArrayList();

    public Cart() {
    }

    public Cart(User user) {
        this.user = user;
    }

    public User getUser() {
        return user;
    }

    public void setUser(User user) {
        this.user = user;
    }

    public List getItems() {
        return items;
    }

    public void setItems(List items) {
        this.items = items;
    }

    public void addItem(CartItem item) {
        if (item == null) {
            return;
        }
        items.add(item);
    }

    public void removeItem(CartItem item) {
        items.remove(item);
    }

    public BigDecimal getTotal() {
        BigDecimal total = BigDecimal.ZERO;
        for (int index = 0; index < items.size(); index++) {
            CartItem item = (CartItem) items.get(index);
            total = total.add(item.getSubtotal());
        }
        return total;
    }
}
