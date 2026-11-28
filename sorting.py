
def merge_sort(data):
    if len(data) <= 1:
        return data[:]

    middle = len(data) // 2

    left = merge_sort(data[:middle])
    right = merge_sort(data[middle:])

    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        key1 = (left[i]["Priority"], left[i]["Deadline"])
        key2 = (right[j]["Priority"], right[j]["Deadline"])

        if key1 <= key2:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result
