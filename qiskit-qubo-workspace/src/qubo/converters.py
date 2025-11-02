def binary_to_integer(binary):
    return int(binary, 2)

def integer_to_binary(integer, length=None):
    binary = bin(integer)[2:]  # Convert to binary and remove '0b' prefix
    if length is not None:
        binary = binary.zfill(length)  # Pad with zeros to the left if length is specified
    return binary

def qubo_to_matrix(qubo):
    size = len(qubo)
    matrix = [[0] * size for _ in range(size)]
    for (i, j), value in qubo.items():
        matrix[i][j] = value
        matrix[j][i] = value  # Ensure the matrix is symmetric
    return matrix

def matrix_to_qubo(matrix):
    qubo = {}
    size = len(matrix)
    for i in range(size):
        for j in range(i, size):
            if matrix[i][j] != 0:
                qubo[(i, j)] = matrix[i][j]
    return qubo