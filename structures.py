class MinHeap:
    def __init__(self):
        self.heap = []

    def _parent(self, i):
        return (i - 1) // 2

    def _left_child(self, i):
        return 2 * i + 1

    def _right_child(self, i):
        return 2 * i + 2

    def _sift_up(self, i):
        while i > 0 and self.heap[self._parent(i)] > self.heap[i]:
            parent_idx = self._parent(i)
            self.heap[i], self.heap[parent_idx] = self.heap[parent_idx], self.heap[i]
            i = parent_idx

    def _sift_down(self, i):
        min_idx = i
        left_child_idx = self._left_child(i)
        right_child_idx = self._right_child(i)

        if left_child_idx < len(self.heap) and self.heap[left_child_idx] < self.heap[min_idx]:
            min_idx = left_child_idx

        if right_child_idx < len(self.heap) and self.heap[right_child_idx] < self.heap[min_idx]:
            min_idx = right_child_idx

        if min_idx != i:
            self.heap[i], self.heap[min_idx] = self.heap[min_idx], self.heap[i]
            self._sift_down(min_idx)

    def heappush(self, item):
        self.heap.append(item)
        self._sift_up(len(self.heap) - 1)

    def heappop(self):
        if not self.heap:
            raise IndexError("heappop from empty heap")
        if len(self.heap) == 1:
            return self.heap.pop()

        root = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._sift_down(0)
        return root

    def peek(self):
        if not self.heap:
            raise IndexError("peek from empty heap")
        return self.heap[0]

    def is_empty(self):
        return len(self.heap) == 0

    def __len__(self):
        return len(self.heap)
    

class Deque:
    def __init__(self, items=[]):
        self._items = items

    def is_empty(self):
        return len(self._items) == 0

    def appendleft(self, item):
        self._items.insert(0, item)

    def append(self, item):
        self._items.append(item)

    def popleft(self):
        if self.is_empty():
            raise IndexError("Cannot remove from an empty Deque.")
        return self._items.pop(0)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot remove from an empty Deque.")
        return self._items.pop()

    def size(self):
        return len(self._items)

    def __str__(self):
        return f"Deque({self._items})"

    def __len__(self):
        return self.size()