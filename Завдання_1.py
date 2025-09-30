# Завдання 1. Структури даних. Сортування. Робота з однозв'язним списком

# Клас вузла однозв'язного списку
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


# Клас однозв'язного списку
class LinkedList:
    def __init__(self):
        self.head = None

    # Додавання елементу в кінець списку
    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = new_node

    # Виведення списку
    def print_list(self):
        cur = self.head
        elems = []
        while cur:
            elems.append(cur.data)
            cur = cur.next
        print(" -> ".join(map(str, elems)))

    # 1) Функція реверсування списку
    def reverse(self):
        prev = None
        current = self.head
        while current:
            nxt = current.next
            current.next = prev
            prev = current
            current = nxt
        self.head = prev

    # 2) Сортування злиттям для однозв'язного списку
    def merge_sort(self, head=None):
        if head is None:
            head = self.head

        # якщо список пустий або один елемент
        if head is None or head.next is None:
            return head

        # знаходимо середину списку
        middle = self.get_middle(head)
        next_to_middle = middle.next
        middle.next = None

        # рекурсивне сортування лівої та правої частини
        left = self.merge_sort(head)
        right = self.merge_sort(next_to_middle)

        # об’єднання двох відсортованих частин
        sorted_list = self.sorted_merge(left, right)
        self.head = sorted_list
        return sorted_list

    # допоміжна функція для пошуку середини
    def get_middle(self, head):
        if head is None:
            return head
        slow = head
        fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        return slow

    # допоміжна функція для злиття двох відсортованих списків
    def sorted_merge(self, a, b):
        if a is None:
            return b
        if b is None:
            return a

        if a.data <= b.data:
            result = a
            result.next = self.sorted_merge(a.next, b)
        else:
            result = b
            result.next = self.sorted_merge(a, b.next)
        return result


# 3) Функція для об’єднання двох відсортованих списків у один
def merge_two_sorted_lists(l1, l2):
    dummy = Node(0)
    tail = dummy

    a = l1.head
    b = l2.head

    while a and b:
        if a.data <= b.data:
            tail.next = a
            a = a.next
        else:
            tail.next = b
            b = b.next
        tail = tail.next

    if a:
        tail.next = a
    if b:
        tail.next = b

    merged_list = LinkedList()
    merged_list.head = dummy.next
    return merged_list


# ==================== Тестування ====================
if __name__ == "__main__":
    # створення списку
    llist = LinkedList()
    for val in [7, 2, 9, 1, 5]:
        llist.append(val)

    print("Оригінальний список:")
    llist.print_list()

    # реверсування
    llist.reverse()
    print("Реверсований список:")
    llist.print_list()

    # сортування
    llist.merge_sort()
    print("Відсортований список:")
    llist.print_list()

    # об’єднання двох відсортованих списків
    l1 = LinkedList()
    l2 = LinkedList()
    for v in [1, 3, 5]:
        l1.append(v)
    for v in [2, 4, 6]:
        l2.append(v)

    merged = merge_two_sorted_lists(l1, l2)
    print("Об’єднаний відсортований список:")
    merged.print_list()