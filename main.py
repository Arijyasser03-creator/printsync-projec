
import threading
import time
import csv

results = []


def save_event(mode, thread_name, event):
    results.append({
        "Mode": mode,
        "Thread": thread_name,
        "Event": event,
        "Time": round(time.time() - start_time, 2)
    })


# 1. Race Condition
def race_condition():
    print("\n--- Race Condition ---")

    printer = {"busy": False}
    barrier = threading.Barrier(2)

    def print_document(name):
        if printer["busy"] == False:
            save_event("Race Condition", name, "Printer is available")

            barrier.wait()

            printer["busy"] = True
            save_event("Race Condition", name, "Started printing")

            time.sleep(2)

            save_event("Race Condition", name, "Finished printing")
            printer["busy"] = False

    t1 = threading.Thread(target=print_document, args=("Thread 1",))
    t2 = threading.Thread(target=print_document, args=("Thread 2",))

    t1.start()
    t2.start()

    t1.join()
    t2.join()


# 2. Mutex
def mutex_example():
    print("\n--- Mutex Synchronization ---")

    printer_lock = threading.Lock()

    def print_document(name):
        save_event("Mutex", name, "Waiting for printer")

        with printer_lock:
            save_event("Mutex", name, "Started printing")
            time.sleep(2)
            save_event("Mutex", name, "Finished printing")

    t1 = threading.Thread(target=print_document, args=("Thread 1",))
    t2 = threading.Thread(target=print_document, args=("Thread 2",))

    t1.start()
    t2.start()

    t1.join()
    t2.join()


# 3. Semaphore
def semaphore_example():
    print("\n--- Semaphore Synchronization ---")

    printer_semaphore = threading.Semaphore(1)

    def print_document(name):
        save_event("Semaphore", name, "Waiting for printer")

        with printer_semaphore:
            save_event("Semaphore", name, "Started printing")
            time.sleep(2)
            save_event("Semaphore", name, "Finished printing")

    t1 = threading.Thread(target=print_document, args=("Thread 1",))
    t2 = threading.Thread(target=print_document, args=("Thread 2",))

    t1.start()
    t2.start()

    t1.join()
    t2.join()


# Main Program
start_time = time.time()

print("PRINTER MANAGEMENT SYSTEM")
print("=========================")

race_condition()
mutex_example()
semaphore_example()

with open("simulation_results.csv", "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["Mode", "Thread", "Event", "Time"]
    )
    writer.writeheader()
    writer.writerows(results)

print("\nAll simulations completed!")
print("Results saved in simulation_results.csv")
