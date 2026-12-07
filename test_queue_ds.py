
from queue_ds import Queue

q = Queue()
print(q.is_empty())      
q.enqueue("A")
q.enqueue("B")
q.enqueue("C")
print(q.peek())          
print(q.size())          
print(q.dequeue())       
print(q.dequeue())       
print(q.size())          
print(q.items())           
print(q.dequeue())      
print(q.dequeue())