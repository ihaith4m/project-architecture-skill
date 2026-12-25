<?php

namespace App\Actions\Customers;

use App\Models\Customer;

class CreateCustomer
{
    public function handle(string $name, string $email): Customer
    {
        return Customer::create(['name' => $name, 'email' => strtolower($email)]);
    }
}
