
using System;
using System.IO;
using System.Security.Cryptography;

class Program
{
    static void Main()
    {
        const int size = 1024 * 1024;

        string outputPath =
            Path.GetFullPath(
                "../../../datasets/rng_samples/dotnet_linux_random.bin");
        try
        {
            byte[] randomData =
                RandomNumberGenerator.GetBytes(size);

            Directory.CreateDirectory(
                Path.GetDirectoryName(outputPath)!);

            File.WriteAllBytes(outputPath, randomData);

            Console.WriteLine("Cryptographic Random Data Generator");
            Console.WriteLine("-----------------------------------");
            Console.WriteLine($"File: {outputPath}");
            Console.WriteLine($"Bytes generated: {randomData.Length}");
            Console.WriteLine("Generation successful!");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error: {ex.Message}");
        }
    }
}
