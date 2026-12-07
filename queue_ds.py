

class Node():
  def __init__(self,value):
    self.value= value
    self.next = None


class Queue:
  def __init__(self):
    self.front = None
    self.rear = None
    self._size = 0

  def enqueue(self,item):
    new_node = Node(item)
    if self.rear is None:
      self.front = new_node
      self.rear = new_node
    else:
      self.rear.next = new_node
      self.rear = new_node
    self._size += 1

  def dequeue(self):
    if self.front is None:
      return None
    elif self._size == 1:
      temp = self.front
      self.front = None
      self.rear = None
      self._size = 0
      return temp.value
    else:
      temp = self.front
      self.front = self.front.next
      temp.next = None
      self._size -= 1
      return temp.value

  def peek(self):
    if self.front is  None:
      return None
    else:
      return self.front.value

  def is_empty(self):
    return self._size == 0

  def size(self):
    return self._size

  def items(self):
    if self._size ==0:
      return None
    else:
      temp = self.front
      while temp != None:
        return temp.value
        temp = temp.next
  
  def __iter__(self):
     node = self.front
     while node:
        yield node.value
        node = node.next 
